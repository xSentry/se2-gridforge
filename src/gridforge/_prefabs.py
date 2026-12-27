"""Resolve SE2 prefab defaults without a session or a saved entity."""

from copy import deepcopy
from functools import cached_property
from pathlib import Path

from .project import read

BLOCK_TYPES = {
    "CubeBlockObjectBuilder",
    "FunctionalBlockObjectBuilder",
    "PowerableBlockObjectBuilder",
}


def merge_rows(base, delta):
    """Apply a keyed SE2 list delta. Keys index changes, not all inherited rows."""
    if isinstance(delta, list):
        result = {row["Key"]: row["Value"] for row in delta}
        if len(result) != len(delta):
            raise ValueError("Duplicate prefab component")
        return result
    if delta.get("$DeltaEncoded") is not True:
        raise ValueError("Expected keyed component delta")
    keys = delta["Keys"]
    if len(set(keys)) != len(keys):
        raise ValueError("Duplicate delta keys")
    result = base.copy()
    for key in delta["Removed"]:
        result.pop(key, None)
    seen = set()
    for change in delta["Changed"]:
        i = change["Index"]
        if type(i) is not int or not 0 <= i < len(keys) or i in seen:
            raise ValueError("Invalid prefab component index")
        seen.add(i)
        key = keys[i]
        value = change["Value"]
        if change["Kind"] == "Insert" and key not in result:
            result[key] = value
        elif change["Kind"] == "Update" and key in result:
            previous = result[key]
            if (
                isinstance(previous, dict)
                and isinstance(value, dict)
                and previous.get("$Type") == value.get("$Type")
            ):
                value = {**previous, **value}
            result[key] = value
        else:
            raise ValueError(f"Unresolved prefab change for {key}")
    return result


def short(value):
    return value["$Type"].rsplit(".", 1)[-1] if value else None


def server_path(lib, entry):
    if entry.get("composite") and hasattr(entry, "profile"):
        return entry.profile.path(entry["prefab"], lib.content)
    return lib.content / entry["source"]


class Prefabs:
    def __init__(self, game, sdk):
        self.content = game / "GameData/Vanilla/Content"
        self.sdk = Path(sdk) / "GameData/Vanilla"
        if not (self.sdk / "Assets/Templates").is_dir():
            raise ValueError(
                "Supply the matching Mod SDK root with --sdk or GRIDFORGE_SDK"
            )
        self.cache = {}
        self.costs = {}
        self.profile = None

    @cached_property
    def bases(self):
        result = {}
        for path in (self.content / "Templates").rglob("*.def"):
            guid = read(path)["$Value"]["Guid"]
            if guid in result:
                raise ValueError("Duplicate template definition ID")
            result[guid] = path
        return result

    def definition(self, path):
        if path not in self.cache:
            source = read(path)
            if self.profile and not path.is_relative_to(self.content):
                key = source["$Value"]["Guid"]
                if self.profile.path(key, self.content) != path:
                    raise ValueError(f"Incorrect definition source for {key}")
                self.cache[path] = source["$Value"]
                return self.cache[path]
            peer = self.sdk / "Content" / path.relative_to(self.content)
            if not peer.is_file() or source != read(peer):
                raise ValueError(f"SDK and game disagree on {path.name}")
            self.cache[path] = source["$Value"]
        return self.cache[path]

    def chain(self, path):
        seen = set()
        while True:
            if path in seen:
                raise ValueError("Cyclic prefab inheritance")
            seen.add(path)
            record = self.definition(path)
            if self.profile and record.get("Guid") in self.profile.overrides:
                override = self.profile.path(
                    self.profile.overrides[record["Guid"]], self.content
                )
                if override not in seen:
                    yield self.definition(override)
            yield record
            if self.profile and not path.is_relative_to(self.content):
                base = self.profile.info["parents"].get(record["Guid"])
                if not base:
                    break
                path = self.profile.path(base, self.content)
                continue
            partial = (
                self.sdk / "Assets" / path.relative_to(self.content)
            ).with_suffix(".partialdef")
            if not partial.is_file():
                break
            base = read(partial)["$Value"]["BaseDefinition"]
            if base not in self.bases:
                raise ValueError(f"Missing SDK base for {path.name}")
            path = self.bases[base]

    def rows(self, path):
        layers = [
            row["_entity"]["ObjectBuilders"]
            for row in self.chain(path)
            if "ObjectBuilders" in row.get("_entity", {})
        ]
        rows = {}
        for delta in reversed(layers):
            rows = merge_rows(rows, delta)
        return rows

    def cost(self, folder, guid):
        candidates = [
            p for p in folder.glob("*.def") if read(p)["$Value"].get("Guid") == guid
        ]
        if self.profile and guid in self.profile.owners:
            candidates = [self.profile.path(guid, self.content)]
        if len(candidates) != 1:
            raise ValueError(f"Missing or ambiguous block definition in {folder.name}")
        for definition in self.chain(candidates[0]):
            if "PCU" in definition:
                cost = definition["PCU"]
                if type(cost) is not int or cost < 0:
                    raise ValueError("Invalid block PCU")
                return cost
        raise ValueError(f"No PCU rating for {candidates[0].name}")

    def resolve(self, server, composition, key):
        path = self.content / server
        composite = path.with_name(composition)
        if self.profile and key in self.profile.owners:
            ix = self.profile.indices[self.profile.owners[key]]
            block = next(b for b in ix.blocks.values() if b["composite"] == key)
            path = self.profile.path(block["prefab"], self.content)
            composite = self.profile.path(key, self.content)
        if self.definition(path)["_entity"]["Definition"] != key:
            raise ValueError("Server composite changed")
        comp = self.definition(composite)
        if comp["Guid"] != key:
            raise ValueError("Composite identity mismatch")
        rows = self.rows(path)
        # Match the block component by its stable key, including reordered slots.
        blocks = [k for k, v in rows.items() if short(v) in BLOCK_TYPES]
        pivot = None
        if blocks:
            components = comp["Components"]
            if len(blocks) != 1:
                raise ValueError(f"Expected one block identity in {server}")
            if isinstance(components, list):
                ids = [
                    r["Value"]["Definition"]
                    for r in components
                    if r["Key"] == blocks[0]
                ]
            else:
                if blocks[0] not in components["Keys"]:
                    raise ValueError(f"Expected one block identity in {server}")
                slot = components["Keys"].index(blocks[0])
                ids = [
                    x["Value"]["Definition"]
                    for x in components["Changed"]
                    if x["Index"] == slot
                ]
            if len(ids) != 1 or not ids[0]:
                raise ValueError(f"Missing block definition for {server}")
            pivot = ids[0]
            self.costs[key] = self.cost(path.parent, pivot)
        if (
            sum(short(v) == "HierarchyComponentObjectBuilder" for v in rows.values())
            != 1
        ):
            raise ValueError(f"Invalid hierarchy for {server}")
        return rows, pivot


def snapshot(key, rows):
    return {
        "Definition": key,
        "Components": list(rows),
        "ObjectBuilders": [v["$Type"] if v else None for v in rows.values()],
    }


def instantiate(rows, overrides):
    """Keep independent equipment defaults on every instance."""
    pending = overrides.copy()
    builders = []
    for key, source in rows.items():
        value = deepcopy(source)
        name = short(value)
        # Older prefab defaults include retired fields. Only neutral values can
        # be omitted. Other values must pass through the native serializer.
        if name in BLOCK_TYPES and value.get("PreviewOnly") is False:
            del value["PreviewOnly"]
        if name == "ContractBlockObjectBuilder" and value.get("Id") is None:
            value.pop("Id", None)
        if (
            name == "TimerExplosiveBlockComponentObjectBuilder"
            and value.get("CountdownStartDateTime") is None
        ):
            value.pop("CountdownStartDateTime", None)
        if name in pending:
            value.update(pending.pop(name))
        builders.append({"Key": key, "Value": value})
    if pending:
        raise ValueError(f"Missing prefab components: {sorted(pending)}")
    return builders
