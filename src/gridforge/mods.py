"""Read local SE2 projects as data. Discovery never mounts mods or loads their code."""

import hashlib
import os
import re
from collections import defaultdict
from pathlib import Path
from uuid import UUID

from .project import read


def steam_libraries():
    steam = os.getenv("GRIDFORGE_STEAM")
    if not steam and os.name == "nt":
        import winreg

        try:
            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam"
            ) as key:
                steam = winreg.QueryValueEx(key, "SteamPath")[0]
        except OSError:
            steam = str(Path(os.environ["ProgramFiles(x86)"]) / "Steam")
    if not steam:
        return
    root = Path(steam)
    yield root
    config = root / "steamapps/libraryfolders.vdf"
    if config.is_file():
        for path in re.findall(r'"path"\s+"([^"]+)"', config.read_text("utf-8-sig")):
            yield Path(path.replace("\\\\", "\\"))


def installed():
    for lib in dict.fromkeys(steam_libraries()):
        root = lib / "steamapps/workshop/content/1133870"
        for path in sorted(root.glob("*/*.vrgproj")):
            if path.parent.name.isdecimal():
                yield path, path.parent.name


def guid(value):
    return str(UUID(str(value)))


def project(path, workshop=None):
    if path.is_dir():
        matches = list(path.glob("*.vrgproj"))
        if len(matches) != 1:
            raise ValueError(f"Expected one mod project in {path}")
        path = matches[0]
    value = read(path)["$Value"]
    if value["Type"] != "Mod":
        raise ValueError(f"Expected a Mod project in {path.name}")
    identity = value["ProjectID"]
    service = identity.get("ModId") or {}
    if workshop and service.get("ServiceName") == "Steam":
        item = int.from_bytes(UUID(service["Id"]).bytes[8:], "little")
        if item and str(item) != workshop:
            raise ValueError(f"Steam item identity mismatch for {workshop}")
    return dict(
        name=value["Name"],
        project=guid(identity["Guid"]),
        workshop=workshop,
        version=value.get("Version"),
        dependencies=[guid(r["Guid"]) for r in value.get("ProjectDependencies", [])],
        scripts=(path.parent / "Scripts").is_dir(),
    )


def content_path(root, relative):
    file = (root / relative).resolve()
    if not file.is_relative_to(root.resolve()) or not file.is_file():
        raise ValueError(f"Missing or external mod file {relative}")
    return file


def digest(root):
    h = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        if path.is_file() and (
            path.suffix.lower() == ".vrgproj"
            or path.relative_to(root).parts[0].lower()
            in ("assets", "content", "scripts")
        ):
            relative = path.relative_to(root).as_posix()
            h.update(relative.encode() + b"\0")
            one=hashlib.sha256()
            with content_path(root,relative).open("rb") as stream:
                for chunk in iter(lambda:stream.read(1024*1024),b""):
                    one.update(chunk)
            h.update(one.digest())
    return h.hexdigest()


def references(value):
    rows = value.get("Components", [])
    if isinstance(rows, dict):
        rows = rows["Changed"]
    return [
        guid(r["Value"]["Definition"])
        for r in rows
        if (r.get("Value") or {}).get("Definition")
    ]


class Index:
    """Follow server binding -> composite -> block, including nonstandard filenames."""

    def __init__(self, root):
        self.content = root / "Content"
        self.paths, self.values, self.types, self.blocks = {}, {}, {}, {}
        self.unresolved = []
        if not self.content.is_dir():
            raise ValueError(f"Missing compiled Content for {root.name}")
        bindings = set()
        for path in sorted(self.content.rglob("*.def")):
            relative = path.relative_to(self.content).as_posix()
            data = read(content_path(self.content, relative))
            value = data["$Value"]
            if not isinstance(value, dict) or not value.get("Guid"):
                continue
            key = guid(value["Guid"])
            if key in self.values:
                raise ValueError(f"Duplicate mod definition {key}")
            self.paths[key] = relative
            self.values[key] = value
            typ = data["$Type"].rsplit(".", 1)[-1].removesuffix("ObjectBuilder")
            self.types[key] = typ
            if typ == "PrefabBindingDefinition" and value.get("ServerComposite"):
                bindings.add(guid(value["ServerComposite"]))
        for key, typ in self.types.items():
            if typ != "PrefabDefinition":
                continue
            raw = self.values[key].get("_entity", {}).get("Definition")
            if not raw:
                continue
            composite = guid(raw)
            if composite not in bindings:
                continue
            if composite not in self.values:
                self.unresolved.append(composite)
                continue
            refs = references(self.values[composite])
            blocks = [
                k
                for k in refs
                if self.types.get(k)
                in (
                    "CubeBlockDefinition",
                    "FunctionalBlockDefinition",
                    "PowerableBlockDefinition",
                )
            ]
            if not blocks:
                continue
            if len(blocks) != 1:
                raise ValueError(f"Ambiguous block component {composite}")
            models = [
                k for k in refs if isinstance(self.values.get(k, {}).get("Model"), str)
            ]
            stem = Path(self.paths[key]).stem
            name = re.sub(r"_Server(?:Prefab)?$", "", stem)
            if name in self.blocks:
                raise ValueError(f"Duplicate block {name}")
            self.blocks[name] = dict(
                prefab=key,
                composite=composite,
                source=self.paths[key],
                composition=self.paths[composite],
                block=blocks[0],
                model=models[0] if len(models) == 1 else None,
                label=(self.values[blocks[0]].get("UIData") or {}).get("Name") or name,
            )


def inventory(local=()):
    rows = []
    seen = set()
    for path, item in [*installed(), *((p, None) for p in local)]:
        try:
            if path.is_dir():
                matches = list(path.glob("*.vrgproj"))
                if len(matches) != 1:
                    raise ValueError(f"Expected one project in {path}")
                path = matches[0]
            if path.resolve() not in seen:
                rows.append((path.resolve(), project(path, item)))
                seen.add(path.resolve())
        except (OSError, ValueError, TypeError, KeyError, AttributeError) as e:
            rows.append((path, dict(workshop=item, error=str(e))))
    return rows


def select(rows, requested, vanilla):
    """Dependency-first order, with stable aliases even for implicit dependencies."""
    ids = defaultdict(list)
    for path, info in rows:
        if "error" not in info:
            for key in (info["workshop"], info["project"], str(path), str(path.parent)):
                if key:
                    ids[key].append((path, info))

    def find(key):
        if len(ids[key]) != 1:
            raise ValueError(f"Missing or ambiguous mod {key}")
        return ids[key][0]

    explicit = {}
    for alias, key in requested.items():
        if not re.fullmatch("[a-zA-Z_][a-zA-Z_0-9]*", alias):
            raise ValueError(f"Invalid mod alias {alias!r}")
        path, info = find(key)
        if info["project"] in explicit:
            raise ValueError(f"Duplicate project {key}")
        explicit[info["project"]] = (alias, path, info)
    pending = set()
    ordered = {}

    def add(key):
        if key == vanilla or key in ordered:
            return
        if key in pending:
            raise ValueError(f"Cyclic mod dependency {key}")
        pending.add(key)
        if key in explicit:
            alias, path, info = explicit[key]
        else:
            path, info = find(key)
            alias = "dep_" + key.replace("-", "")
        for dep in info["dependencies"]:
            add(dep)
        pending.remove(key)
        if alias in (x[0] for x in ordered.values()):
            raise ValueError(f"Duplicate alias {alias}")
        ordered[key] = (alias, path, info)

    for key in explicit:
        add(key)
    return list(ordered.values())


def commands(parser):
    actions = parser.add_subparsers(dest="action", required=True)
    for action in ("list", "inspect", "search", "build", "check", "lock"):
        sub = actions.add_parser(action)
        if action in ("list", "inspect", "search", "build", "check"):
            sub.add_argument("--local", type=Path, action="append", default=[])
        if action in ("inspect", "search"):
            sub.add_argument("text")
        if action == "build":
            sub.add_argument("--game", type=Path, required=True)
            sub.add_argument(
                "--mod", action="append", default=[], metavar="ALIAS=ID_OR_PATH"
            )
            sub.add_argument("--world", type=Path)
            sub.add_argument("--log", type=Path)
        if action in ("build", "lock"):
            sub.add_argument("--output", type=Path, required=action == "lock")
        if action in ("check", "lock"):
            sub.add_argument("file", type=Path)


def compatibility(manifest, rows):
    """Compare a portable lock to installed projects even after the cache expires."""
    from .plan import PlanError

    if (
        manifest.get("schema") != 1
        or not manifest["mods"]
        or not isinstance(manifest.get("blocks"), list)
    ):
        raise ValueError("Invalid mod manifest")
    changes = []
    for mod in manifest["mods"]:
        alias = mod["alias"]
        matches = [
            (path, info)
            for path, info in rows
            if info.get("project") == mod["project"]
            and info.get("workshop") == mod["workshop"]
        ]
        if len(matches) != 1:
            changes.append(
                dict(alias=alias, issue="missing" if not matches else "ambiguous")
            )
            continue
        path, info = matches[0]
        if digest(path.parent) != mod["sha256"]:
            index = Index(path.parent)
            removed = sorted(
                k
                for k in manifest["blocks"]
                if k.startswith(alias + ":") and k.split(":", 1)[1] not in index.blocks
            )
            changes.append(
                dict(
                    alias=alias,
                    issue="changed",
                    version=info["version"],
                    missing_blocks=removed,
                )
            )
    if changes:
        raise PlanError(
            "mods", "Rebuild and review changed dependencies", changes=changes
        )
    return dict(ok=True, profile=manifest["profile"], checked="installed projects")


def run(args):
    from ._profile import build
    from .catalog import load_catalog
    from .project import parse
    from .cli import write

    if args.action in ("lock", "check"):
        data = read(args.file)
        if (
            args.action == "check"
            and args.catalog is None
            and isinstance(data, dict)
            and isinstance(data.get("mods"), list)
            and "profile" in data
        ):
            return compatibility(data, inventory(args.local))
        cat = load_catalog(args.catalog)
        if not cat.profile:
            raise ValueError("Select a mod profile with --catalog")
        if args.action == "check" and "profile" in data and "mods" in data:
            if (
                data != cat.profile.manifest(data["blocks"])
                or not set(data["blocks"]) <= cat.keys()
            ):
                raise ValueError("Mod lock differs from selected profile")
            return dict(ok=True, profile=data["profile"])
        _, plans, _ = parse(data, cat)
        manifest = cat.profile.manifest(p.kind for plan in plans for p in plan.parts)
        if args.action == "lock":
            write(args.output, manifest)
        return manifest
    requested = {}
    for spec in getattr(args, "mod", []):
        alias, sep, key = spec.partition("=")
        if not sep and alias.isdecimal():
            key, alias, sep = alias, "mod_" + alias, "="
        if not sep or not key or alias in requested:
            raise ValueError("Use unique --mod alias=id or alias=path")
        if Path(key).exists():
            args.local.append(Path(key))
            key = str(Path(key).resolve())
        requested[alias] = key
    rows = inventory(dict.fromkeys(args.local))
    if args.action == "build":
        folder, cat = build(args, rows, requested)
        return dict(
            catalog=str(folder / "catalog.json"),
            count=len(cat),
            geometry=cat.profile.info["geometry"],
            mods=cat.profile.requirements(),
            blocks=sorted(k for k in cat if ":" in k),
        )
    result = []
    for path, info in rows:
        if args.action == "inspect" and args.text not in (
            info.get("project"),
            info.get("workshop"),
            info.get("name"),
            str(path),
        ):
            continue
        if "error" in info:
            result.append(info)
            continue
        try:
            index = Index(path.parent)
            blocks = index.blocks
            if args.action == "search":
                blocks = {
                    k: v
                    for k, v in blocks.items()
                    if args.text.casefold()
                    in f"{k} {v['label']} {info['name']}".casefold()
                }
                if not blocks:
                    continue
            result.append(
                dict(
                    info,
                    candidates=len(blocks),
                    unresolved=index.unresolved,
                    **({} if args.action == "list" else dict(blocks=blocks)),
                )
            )
        except (ValueError, TypeError, KeyError, AttributeError, OSError) as exc:
            result.append(dict(info, error=str(exc)))
    if args.action == "inspect":
        if len(result) != 1:
            raise ValueError("Missing or ambiguous project")
        return result[0]
    return result
