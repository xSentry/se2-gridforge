"""Private, reproducible catalogue profiles for compiled mod projects."""

import os
import tempfile
from pathlib import Path

from .catalog import checked, extract, fingerprint, load_catalog, probe_rows
from .installation import game_version, identity
from .mods import Index, content_path, digest, guid, project, references, select
from .project import read

MANIFEST = "gridforge-mods.json"
REVISION = 3


def classify(types):
    if "ConnectorDefinition" in types:
        return "connector"
    if "ItemConverterDefinition" in types:
        return "production"
    if "ProjectileWeaponDefinition" in types:
        return "service"
    if "ConveyorComponentDefinition" in types:
        return "cargo" if "InventoryDefinition" in types else "line"


def inherited_model(ix, block, parents, vanilla, base, content):
    # A copied composite may have no model delta at all. Verify the exact
    # untouched keyed slot before using the already measured stock geometry.
    parent = parents.get(block["composite"])
    if parent not in vanilla:
        return
    source = vanilla[parent]
    comp = read(content_path(content, source))["$Value"]["Components"]
    changes = ix.values[block["composite"]]["Components"]
    if not isinstance(comp, dict) or not isinstance(changes, dict):
        return
    modified = set(changes["Removed"]) | {
        changes["Keys"][r["Index"]] for r in changes["Changed"]
    }
    for row in comp["Changed"]:
        key = (row.get("Value") or {}).get("Definition")
        if key not in vanilla or comp["Keys"][row["Index"]] in modified:
            continue
        model = read(content_path(content, vanilla[key]))["$Value"].get("Model")
        if not isinstance(model, str):
            continue
        for kind, entry in base.items():
            if (
                entry.get("source")
                and Path(entry["source"]).parent == Path(source).parent
            ):
                server = read(content_path(content, entry["source"]))["$Value"]
                if (
                    server.get("_entity", {}).get("Definition") == parent
                    and server["Guid"] == entry["prefab"]
                ):
                    return kind, key


def components(ix, block, vanilla, content):
    result = {}
    for key in references(ix.values[block["composite"]]):
        if key in ix.types:
            typ = ix.types[key]
        elif key in vanilla:
            data = read(content_path(content, vanilla[key]))
            typ = data["$Type"].rsplit(".", 1)[-1].removesuffix("ObjectBuilder")
        else:
            continue
        result[key] = typ
    return result


def home():
    return Path(os.environ.get("LOCALAPPDATA", Path.home())) / "GridForge/profiles"


def mapping(cache):
    result = {}
    for pair in cache["Mapping"]:
        key = pair["ResourceHandle"].removeprefix("{G}")
        path = pair["FileHandle"].replace("\\", "/")
        if key in result and result[key] != path:
            raise ValueError(f"Duplicate resource {key}")
        result[key] = path
    return result


def geometry(value):
    def point(v):
        return [v[k] for k in "XYZ"]

    box = value["Occupancy"]["Bounds"]
    lo, hi = point(box["Min"]), point(box["Max"])
    mounts = {
        k: sorted(map(point, pts))
        for k, pts in (value.get("MountPointSurfels") or {}).items()
        if pts
    }
    return dict(
        min=lo,
        size=[b - a + 1 for a, b in zip(lo, hi)],
        faces=sorted(mounts),
        mounts=mounts,
    )


def generated(cache):
    result = {}
    for typ, info in cache["BlobData"].items():
        if typ.endswith(".GeneratedBlockData"):
            for row in info["Data"]["$Value"]:
                key = row["$Key"].removeprefix("{G}")
                if key in result:
                    raise ValueError(f"Duplicate generated block data {key}")
                result[key] = row["$Value"]
    return result


class Entry(dict):
    """Keep local paths and the definition graph out of serialized block rows."""


class Requirements:
    def __init__(self, info):
        self.info = info

    def requirements(self):
        return {
            m["alias"]: {k: m[k] for k in ("project", "sha256", "workshop") if m[k]}
            for m in self.info["mods"]
        }

    def check(self, mods):
        required = self.requirements()
        if not isinstance(mods, dict) or not mods or not set(mods) <= set(required):
            raise ValueError("Missing or unknown mod aliases in selected profile")
        for alias, decl in mods.items():
            if (
                not isinstance(decl, dict)
                or not ("workshop" in decl or "project" in decl)
                or any(
                    required[alias].get(k) != v or k not in required[alias]
                    for k, v in decl.items()
                )
            ):
                raise ValueError(f"Mod identity or revision mismatch for {alias}")
        declared = {required[k]["project"] for k in mods}
        for mod in reversed(self.info["mods"]):
            if mod["project"] in declared:
                declared.update(mod["dependencies"])
        if any(m["project"] not in declared for m in self.info["mods"]):
            raise ValueError("Profile contains undeclared mods")

    def manifest(self, kinds):
        return dict(
            schema=1,
            build=self.info["build"],
            profile=self.info["id"],
            mods=self.info["mods"],
            blocks=sorted({k for k in kinds if k and ":" in k}),
        )


class Profile(Requirements):
    def __init__(self, info, paths):
        self.info = info
        self.roots = {alias: Path(path) for alias, path in paths.items()}
        self.indices = {}
        self.owners = {}
        self.overrides = {}
        if info.get("revision") != REVISION:
            raise ValueError("Rebuild this outdated mod catalogue")
        for mod in info["mods"]:
            alias = mod["alias"]
            root = self.roots[alias]
            if (
                digest(root) != mod["sha256"]
                or project(root, mod["workshop"])["project"] != mod["project"]
            ):
                raise ValueError(f"Mod {alias} changed. Rebuild the catalogue profile")
            index = self.indices[alias] = Index(root)
            for key in index.paths:
                if key in self.owners:
                    raise ValueError(
                        f"Duplicate definition {key} in {alias} and {self.owners[key]}"
                    )
                self.owners[key] = alias
        for key in info["overrides"]:
            base = info["parents"][key]
            if base in self.overrides:
                raise ValueError(f"Conflicting mod overrides of {base}")
            self.overrides[base] = key

    def path(self, key, vanilla):
        if key in self.owners:
            ix = self.indices[self.owners[key]]
            return content_path(ix.content, ix.paths[key])
        if key not in self.info["vanilla"]:
            raise ValueError(f"Missing inherited definition {key}")
        return content_path(vanilla, self.info["vanilla"][key])

    def component_paths(self, kind, content):
        alias, stem = kind.split(":", 1)
        ix = self.indices[alias]
        for key in references(ix.values[ix.blocks[stem]["composite"]]):
            if key in self.owners or key in self.info["vanilla"]:
                yield self.path(self.overrides.get(key, key), content)

    def chain(self, key, vanilla):
        seen = set()
        while key in self.owners:
            if key in seen:
                raise ValueError(f"Cyclic mod inheritance {key}")
            seen.add(key)
            yield self.path(key, vanilla)
            key = self.info["parents"].get(key)
        if key:
            yield self.path(key, vanilla)


def restore(data, path):
    if (
        set(data) != {"schema", "profile", "blocks", "sha256"}
        or type(data["schema"]) is not int
        or data["sha256"] != fingerprint([data["profile"], data["blocks"]])
    ):
        raise ValueError("Mod catalogue digest mismatch")
    info = data["profile"]
    profile = Profile(info, read(path.with_name("bindings.json")))
    rows = checked(data["blocks"], modded=True)
    rows.profile = profile
    rows.build = info["build"]
    for name, row in rows.items():
        if ":" in name:
            alias, stem = name.split(":", 1)
            indexed = profile.indices[alias].blocks[stem]
            if any(row.get(k) != v for k, v in indexed.items()):
                raise ValueError(f"Stale block identity {name}")
        entry = rows[name] = Entry(row)
        if row.get("stock"):
            entry.stock = rows[row["stock"]]
        entry.profile = profile
    return rows


def batch(cmd, requests, temp):
    from .blueprint import execute, dump

    file = temp / "requests.json"
    dump(file, [[str(a), str(b), mode] for a, b, mode in requests])
    execute([*cmd, file, "-", "batch"])


def decode(cmd, file, mode, target):
    from .blueprint import execute

    execute([*cmd, file, target, mode])
    return read(target)["$Value"]


def build(args, inventory, requested):
    from .blueprint import build_reader, dump

    game = args.game.resolve()
    content = game / "GameData/Vanilla/Content"
    version = game_version(game)
    installation = identity(game, version)
    vanilla = guid(
        read(content.parent / "Vanilla.vrgproj")["$Value"]["ProjectID"]["Guid"]
    )
    path = args.catalog or Path(
        os.environ.get(
            "GRIDFORGE_CATALOG",
            home().parent / "catalogs" / installation / "catalog.json",
        )
    )
    base = load_catalog(path)
    if base.build != version or base.profile:
        raise ValueError("Use a matching vanilla base catalogue")
    records = probe_rows(args.log) if args.log else None
    if records is not None:
        fresh = extract(args.log, content, records=records)
        if fresh.keys() != base.keys():
            raise ValueError("Incomplete modded vanilla catalogue")
        base = fresh
    with tempfile.TemporaryDirectory() as tmp:
        temp = Path(tmp)
        cmd = None
        if args.world:
            cmd = build_reader(game, temp)
            world = decode(
                cmd, args.world / "modlist.vrb", "world", temp / "world.json"
            )
            for row in world["Records"]:
                key = guid(row["Project"]["Guid"])
                if key != vanilla:
                    requested.setdefault("world_" + key.replace("-", ""), key)
        selected = select(inventory, requested, vanilla)
        if not selected:
            raise ValueError(
                "Specify --mod alias=workshop_id, alias=project_path or --world"
            )
        mods = [dict(meta, alias=a, sha256=digest(p.parent)) for a, p, meta in selected]
        paths = {a: str(p.parent) for a, p, _ in selected}
        key = fingerprint(
            [
                REVISION,
                installation,
                fingerprint(base),
                mods,
                fingerprint(records) if records else None,
            ]
        )
        output = args.output or home() / key
        if not args.output and (output / "catalog.json").is_file():
            return output, load_catalog(output / "catalog.json")
        requests = [(content / "contentcache.vrb", temp / "vanilla.json", "mapping")]
        for alias, path, _ in selected:
            requests.extend(
                [
                    (
                        path.parent / "Content" / filename,
                        temp / (alias + "." + mode + ".json"),
                        mode,
                    )
                    for filename, mode in [
                        ("contentcache.vrb", "cache"),
                        ("definitionsets.vrb", "sets"),
                    ]
                ]
            )
        batch(cmd or build_reader(game, temp), requests, temp)
        vanilla_paths = mapping(read(temp / "vanilla.json")["$Value"])
        parents, overrides, resources, candidates = {}, [], {}, {}
        referenced = set()
        from .blueprint import definitions as installed_definitions

        _, servers, changed = installed_definitions(content, base)
        if changed:
            raise ValueError(f"Stale vanilla catalogue entries: {changed}")
        composites = set(servers)
        prefabs = {v["prefab"] for v in base.values()}
        for alias, path, _ in selected:
            ix = Index(path.parent)
            if ix.unresolved:
                raise ValueError(
                    f"Unresolved server bindings in {alias}: {ix.unresolved}"
                )
            if ix.paths.keys() & vanilla_paths.keys():
                raise ValueError(f"Mod {alias} reuses vanilla identifiers")
            cache = read(temp / (alias + ".cache.json"))["$Value"]
            definitions = read(temp / (alias + ".sets.json"))["$Value"]
            sets = definitions["DefinitionSets"]["World"]["_definitions"]
            for id_, spec in sets.items():
                if id_ not in ix.values:
                    continue
                if spec["PartialKind"] in ("Copy", "Override"):
                    parents[id_] = guid(spec["BaseGuid"])
                if spec["PartialKind"] == "Override":
                    overrides.append(id_)
            files = mapping(cache)
            for id_, relative in files.items():
                if relative.lower().endswith((".dds", ".vrm")):
                    if id_ in resources:
                        raise ValueError(f"Duplicate mod asset {id_}")
                    resources[id_] = [alias, relative]
            geometry_data = generated(cache)
            for stem, block in ix.blocks.items():
                name = alias + ":" + stem
                prefab = block["prefab"]
                if prefab in prefabs or block["composite"] in composites:
                    raise ValueError(f"Ambiguous prefab or composite for {name}")
                prefabs.add(prefab)
                composites.add(block["composite"])
                model = (
                    ix.values.get(block["model"], {})
                    .get("Model", "")
                    .removeprefix("{G}")
                )
                if records is not None:
                    if prefab not in records:
                        raise ValueError(f"Missing native probe block {name}")
                    bounds = records[prefab]
                elif model in geometry_data:
                    bounds = geometry(geometry_data[model])
                else:
                    bounds = None
                candidates[name] = dict(block, resource=model)
                if not block["model"]:
                    inherited = inherited_model(
                        ix, block, parents, vanilla_paths, base, content
                    )
                    if inherited:
                        stock, model_key = inherited
                        referenced.add(model_key)
                        candidates[name].update(stock=stock, stock_model=model_key)
                        if records is None:
                            bounds = {
                                field: base[stock][field]
                                for field in ("min", "size", "faces", "mounts")
                                if field in base[stock]
                            }
                if bounds is not None:
                    candidates[name].update(bounds)
                types = components(ix, block, vanilla_paths, content)
                referenced.update(types)
                candidates[name].update(components=types, role=classify(types.values()))
        info = dict(
            revision=REVISION,
            id=key,
            build=version,
            installation=installation,
            mods=mods,
            parents=parents,
            vanilla={
                k: vanilla_paths[k]
                for k in set(parents.values()) | referenced
                if k in vanilla_paths
            },
            overrides=overrides,
            resources=resources,
            geometry="probe" if records else "generated",
        )
        profile = Profile(info, paths)
        for name, row in candidates.items():
            if "size" not in row:
                raise ValueError(
                    f"No generated occupancy for {name}. Supply a complete native --log"
                )
            row["profile"] = key
        for overridden in overrides:
            ix = profile.indices[profile.owners[overridden]]
            if records is None and (
                ix.types[overridden]
                in (
                    "EntityCompositeDefinition",
                    "PrefabDefinition",
                    "BlockModelComponentDefinition",
                )
                or {
                    "BoundingBox",
                    "MountPoints",
                    "MountPointGeneratorSettings",
                    "Model",
                }
                & ix.values[overridden].keys()
            ):
                raise ValueError("Geometry override requires native --log")
        for key_ in parents:
            list(profile.chain(key_, content))
        combined = {
            **{k: dict(row, profile=key) for k, row in base.items()},
            **candidates,
        }
        checked(combined, modded=True)
        if identity(game, version) != installation:
            raise ValueError("Installation changed during mod indexing")
        output.parent.mkdir(exist_ok=True, parents=True)
        with tempfile.TemporaryDirectory(dir=output.parent) as stage:
            folder = Path(stage) / "profile"
            folder.mkdir()
            dump(folder / "bindings.json", paths)
            dump(folder / "mods.lock.json", profile.manifest(candidates))
            dump(
                folder / "catalog.json",
                dict(
                    schema=2,
                    profile=info,
                    blocks=combined,
                    sha256=fingerprint([info, combined]),
                ),
            )
            rows = load_catalog(folder / "catalog.json")
            if output.exists():
                raise ValueError("Choose a fresh profile destination")
            folder.rename(output)
        return output, rows


def cached_for(data):
    candidates = []
    for path in home().glob("*/catalog.json"):
        doc = read(path)
        info = doc["profile"]
        if info.get("revision") != REVISION:
            continue
        profile = Requirements(info)
        try:
            if "catalogue" in data:
                if fingerprint(doc["blocks"]) != data["catalogue"]:
                    continue
            elif "profile" in data:
                if data["profile"] != info["id"]:
                    continue
            else:
                profile.check(data["mods"])
        except ValueError:
            continue
        candidates.append(path)
    if len(candidates)>1:
        current=[]
        for path in candidates:
            try:
                load_catalog(path)
            except (ValueError,OSError,KeyError):
                continue
            current.append(path)
        candidates=current
    if len(candidates) > 1 and "mods" in data and "profile" not in data:
        probed = [
            path for path in candidates if read(path)["profile"]["geometry"] == "probe"
        ]
        if len(probed) == 1:
            return probed[0]
    if len(candidates) != 1:
        raise ValueError(
            "Build a matching profile with mods build or choose one with --catalog"
        )
    return candidates[0]


def save_manifest(bridge, scene, out):
    from .blueprint import dump

    if getattr(bridge.catalog, "profile", None):
        kinds = (bridge.index.get(b["id"]) for g in scene["grids"] for b in g["blocks"])
        dump(out / MANIFEST, bridge.catalog.profile.manifest(kinds))
