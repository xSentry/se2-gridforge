"""Read installed Mod SDK sources in place. Never serialize meshes or textures."""

import json
from functools import cached_property
from pathlib import Path


def _read(path):
    return json.loads(path.read_bytes())["$Value"]


def _id(value):
    return value.removeprefix("{G}")


def _index(folder, pattern):
    return {
        _read(p)["AssetID"]: p.with_suffix("") for p in folder.rglob(pattern + ".meta")
    }


def xyz(values):
    return tuple(float(str(values[k]).removeprefix("Rotate")) for k in "XYZ")


class SDK:
    def __init__(self, path):
        vanilla = Path(path).resolve() / "GameData/Vanilla"
        self.content = vanilla / "Content"
        self.assets = vanilla / "Assets"
        if not all((p / "Blocks").is_dir() for p in (self.content, self.assets)):
            raise ValueError(
                "Choose the Mod SDK folder containing GameData/Vanilla/Assets and Content"
            )
        self.notes = set()

    @cached_property
    def materials(self):
        result = {}
        for group in ("BlockMaterials", "ArmorSkins"):
            for path in (self.content / group).rglob("*.def"):
                item = _read(path)
                if "ColorMetalTexture" in item:
                    result[item["Guid"]] = item
        return result

    @cached_property
    def textures(self):
        return {
            key: self.content / path.relative_to(self.assets).with_suffix(".dds")
            for group in ("BlockMaterials", "ArmorSkins")
            for key, path in _index(self.assets / group, "*.comptex").items()
        }

    @cached_property
    def plates(self):
        shared = self.assets / "Armors/Shared"
        return _index(shared, "*.armorside"), _index(shared, "*.fbx")

    @cached_property
    def composites(self):
        return {
            **_index(self.assets / "Armors", "*.comparm"),
            **_index(self.assets / "Blocks/DetailingBlocks", "*.comparm"),
        }

    def armor(self, folder, model):
        shape = self.composites[model]
        sides, meshes = self.plates
        skin = "HeavyArmor" if folder.name == "Heavy" else "LightArmor"
        material = _read(
            self.content
            / "ArmorSkins"
            / skin
            / "Standard/V1"
            / f"{skin}_Standard_V1.def"
        )
        self.notes.add(
            "Armor uses the standard V1 skin without procedural tile selection or displacement"
        )
        for face in _read(shape)["SideMeshes"]:
            side = _read(sides[_id(face["SideMesh"])])
            if face.get("PlanarOffset", 0):
                raise ValueError(f"Unsupported plate offset in {shape.name}")
            yield (
                meshes[_id(side["ModelAsset"])],
                side,
                xyz(face["Rotation"]),
                material["Guid"],
            )

    def block(self, kind, entry):
        source = (self.content / entry.get("source", "")).resolve()
        if (
            not source.is_relative_to(self.content)
            or source.name != kind + "_Server.def"
            or not source.is_file()
        ):
            raise ValueError(
                f"Missing SDK server source for {kind!r}. Use a matching GridForge catalogue with source paths"
            )
        if _read(source)["Guid"] != entry["prefab"]:
            raise ValueError(f"Catalogue and SDK prefab mismatch for {kind!r}")
        folder = self.assets / source.parent.relative_to(self.content)
        definitions = [_read(p) for p in source.parent.glob(kind + "_*Definition.def")]
        candidates = [
            p
            for p in source.parent.glob("*.def")
            if "BlockModelDefinition" in p.name or "ArmorBlockDefinition" in p.name
        ]
        exact = [p for p in candidates if p.name.startswith(kind + "_")]
        models = [
            d
            for d in map(_read, exact or candidates)
            if isinstance(d.get("Model"), str)
        ]
        if not models:
            models = [d for d in definitions if isinstance(d.get("Model"), str)]
        if len(models) != 1:
            raise ValueError(f"Expected one SDK block model for {kind!r}")
        definition = models[0]
        key = _id(definition["Model"])
        if key in self.composites:
            yield from self.armor(folder, key)
            return
        files = _index(folder, "*.model")
        if key not in files:
            files = _index(folder.parent, "*.model")
        yield from self.model(files[key])
        changes = definition.get("Dummies", {})
        dummies = [
            d["Value"]
            for d in (
                changes.get("Changed", []) if isinstance(changes, dict) else changes
            )
            if "Value" in d
        ]
        anchors = {
            d["Name"]: xyz(d["Transform"]["Transform"]["Position"])
            for d in dummies
            if d.get("Name")
            and "Position" in d.get("Transform", {}).get("Transform", {})
        }
        used = {key}
        attachment = next(
            (
                v
                for k, v in anchors.items()
                if k.lower() in ("subpart", "headsubpart", "rotatingsubparts")
            ),
            None,
        )
        for path in source.parent.rglob("*ModelComponentDefinition.def"):
            if not attachment and not any(k.endswith("Closed") for k in anchors):
                break
            part = _id(_read(path)["Model"])
            if part not in files or part in used:
                continue
            label = files[part].stem.removeprefix(files[key].stem + "_")
            if label + "Closed" in anchors:
                delta = anchors[label + "Closed"]
                self.notes.add(
                    f"{kind} shown closed regardless of declared route apertures"
                )
                yield from self.model(files[part], delta=delta)
            elif attachment:
                self.notes.add(f"{kind} moving parts approximated at rest")
                yield from self.model(files[part], delta=attachment)
            else:
                continue
            used.add(part)
        if any(
            k not in used and "nonfractured" in str(p.parent).lower()
            for k, p in files.items()
        ):
            self.notes.add(f"{kind} may omit moving subparts or alternate models")
        for spec in definitions:
            if "WheelPrefab" in spec:
                # The suspension and its wheel are separate SDK prefabs.
                wheel = next(
                    p
                    for p in source.parent.glob("*_Server.def")
                    if _read(p)["Guid"] == spec["WheelPrefab"]
                )
                driver = _read(
                    next(
                        wheel.parent.glob(
                            wheel.name.removesuffix("_Server.def")
                            + "*ModelComponentDefinition.def"
                        )
                    )
                )
                wheels = _index(self.assets / "Blocks/Wheels", "*.model")
                rest = next(
                    d
                    for d in dummies
                    if d.get("Name") == "Wheel Rest Position"
                    or (
                        "Name" not in d
                        and "Position" in d.get("Transform", {}).get("Transform", {})
                    )
                )
                position = xyz(rest["Transform"]["Transform"]["Position"])
                self.notes.add(
                    "Wheel positions approximate unloaded suspension at rest"
                )
                yield from self.model(wheels[_id(driver["Model"])], position)

    @staticmethod
    def model(path, offset=None, delta=(0, 0, 0)):
        model = _read(path)
        geo = model["GeometryAssets"][0]
        mesh = _index(path.parent, "*.fbx")[_id(geo["AssetReference"])]
        slots = {
            m["MaterialName"]: m["MaterialReference"]
            for m in model["MaterialAssignments"]
        }
        transform = geo["Transformations"]
        origin = offset or xyz(transform["Translation"])
        transform["Translation"] = dict(
            zip("XYZ", (a + b for a, b in zip(origin, delta)))
        )
        yield mesh, transform, (0, 0, 0), slots
