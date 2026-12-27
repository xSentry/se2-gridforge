"""Read installed Mod SDK sources in place. Never serialize meshes or textures."""

import json
import math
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


def _tile(image, transform, normals):
    """Transform a rectangular tile, reflecting its tangent-space axes too."""
    from PIL import Image, ImageOps

    # A half turn preserves the 2:1 aspect of the standard armor maps.
    axes = {
        "NoTransform": (),
        "Mirrored": (0,),
        "Rotated": (0, 1),
        "RotatedMirrored": (1,),
    }
    if transform not in axes:
        raise ValueError(f"Unknown SDK armor transform {transform!r}")
    for axis in axes[transform]:
        image = image.transpose(
            Image.Transpose.FLIP_TOP_BOTTOM if axis else Image.Transpose.FLIP_LEFT_RIGHT
        )
        if normals:
            channels = list(image.split())
            channels[axis] = ImageOps.invert(channels[axis])
            image = Image.merge("RGBA", channels)
    return image


def _door_position(anchors, label, amount):
    closed = anchors[label + "Closed"]
    if not amount:
        return closed
    opened = anchors.get(label + "Open")
    if opened is None:
        raise ValueError(f"Missing SDK open position for {label!r}")
    return tuple(a + (b - a) * amount for a, b in zip(closed, opened))


class SDK:
    def __init__(
        self, path, *, steer=0, compression=0, door_open=0, geometry_only=False
    ):
        if not (
            -60 <= steer <= 60 and -10 <= compression <= 10 and 0 <= door_open <= 1
        ):
            raise ValueError(
                "Use steer in [-60,60] degrees, compression in [-10,10] cells and door-open in [0,1]"
            )
        self.steer = steer
        self.compression = compression
        self.door_open = door_open
        self.geometry_only = geometry_only
        self.emitters = {}
        self.wheel_meshes = set()
        self.shafts = {}
        self.wheel_contacts = []
        vanilla = Path(path).resolve() / "GameData/Vanilla"
        self.content = vanilla / "Content"
        self.assets = vanilla / "Assets"
        if not all((p / "Blocks").is_dir() for p in (self.content, self.assets)):
            raise ValueError(
                "Choose the Mod SDK folder containing GameData/Vanilla/Assets and Content"
            )
        self.notes = set()
        self.packaged = {}
        self.models = {}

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

    @cached_property
    def armor_tiles(self):
        return {
            path.stem: _read(path)
            for path in (self.content / "ArmorSkins").rglob("PBR*Tiled_*.def")
        }

    def armor_period(self, key):
        spec = self.armor_tiles[key]
        if not key.endswith("_Standard"):
            return (0, 0)  # Rounded side meshes have locked UVs.
        return tuple(spec["TilesCount"][k] * spec["TileSize"][k] for k in "XY")

    def armor_atlas(self, key, channel, resolution, decode):
        """Assemble one repeating set of tiles in memory for the current draw."""
        from PIL import Image

        spec = self.armor_tiles[key]
        nx, ny = (spec["TilesCount"][k] for k in "XY")
        if not (
            1 <= nx <= 8
            and 1 <= ny <= 8
            and nx * ny == len(spec["Tiles"])
            and spec["MaterialInstances"]
        ):
            raise ValueError(f"Invalid tile dimensions for {key}")
        images = []
        for entry in spec["MaterialInstances"]:
            material = self.materials.get(entry["Value"], {})
            path = self.textures.get(_id(material.get(channel) or ""))
            if not path:
                raise ValueError(f"Missing SDK {channel} for {key}")
            images.append(decode(path, min(resolution, 8192 // max(nx, ny))))
        width, height = images[0].size
        if any(im.size != (width, height) for im in images):
            raise ValueError(f"Inconsistent tile sizes for {key}")
        atlas = Image.new("RGBA", (nx * width, ny * height))
        transformed = {}
        for i, tile in enumerate(spec["Tiles"]):
            data = tile["Value"]
            index, transform = data["MaterialIndex"], data["Transform"]
            if not 0 <= index < len(images):
                raise ValueError(f"Invalid material index for {key}")
            pair = index, transform
            if pair not in transformed:
                transformed[pair] = _tile(
                    images[index], transform, channel == "NormalRoughnessTexture"
                )
            atlas.paste(transformed[pair], (i % nx * width, i // nx * height))
        return atlas

    def armor(self, folder, model):
        shape = self.composites[model]
        sides, meshes = self.plates
        skin = "HeavyArmor" if folder.name == "Heavy" else "LightArmor"
        standard = f"PBR{skin}Tiled_Standard"
        if not self.geometry_only:
            if standard not in self.armor_tiles:
                raise ValueError(f"Missing SDK tile definitions for {skin}")
            self.notes.add(
                "Armor approximates SDK tile order, metre scale and transforms without displacement"
            )
        for face in _read(shape)["SideMeshes"]:
            side = _read(sides[_id(face["SideMesh"])])
            if face.get("PlanarOffset", 0):
                raise ValueError(f"Unsupported plate offset in {shape.name}")
            material = standard
            if not self.geometry_only and (variant := side.get("MaterialVariant")):
                name = f"PBR{skin}Tiled_{variant.split('_')[-1]}"
                spec = self.armor_tiles.get(name)
                if spec and all(
                    row["Value"] in self.materials for row in spec["MaterialInstances"]
                ):
                    material = name
                else:
                    self.notes.add(f"{variant} uses fallback standard armor")
            yield (
                meshes[_id(side["ModelAsset"])],
                side,
                xyz(face["Rotation"]),
                material,
            )

    def server(self, kind, entry):
        if ":" in kind:
            return entry.profile.path(entry["prefab"], self.content)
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
        return source

    def definition(self, kind, entry):
        source = self.server(kind, entry)
        if entry.get("stock") and hasattr(entry, "stock"):
            return self.definition(entry["stock"], entry.stock)
        if ":" in kind:
            from .systems import Ratings
            from .mods import references

            profile = entry.profile
            index = profile.indices[kind.split(":")[0]]
            ratings = Ratings(self)
            ratings.profile = profile
            model = ratings.inherited(profile.path(entry["model"], self.content))
            return (
                source,
                [
                    index.values[k]
                    for k in references(index.values[entry["composite"]])
                    if k in index.values
                ],
                model,
            )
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
        return source, definitions, models[0]

    def block(self, kind, entry):
        if entry.get("stock") and hasattr(entry, "stock"):
            yield from self.block(entry["stock"], entry.stock)
            return
        if kind in self.models:
            path = self.models[kind]
            zero = dict.fromkeys("XYZ", 0)
            yield (
                path,
                dict(Rotation=zero, Translation=zero, Scale=1),
                (0, 0, 0),
                self.packaged[path][0],
            )
            return
        source, definitions, definition = self.definition(kind, entry)
        folder = self.assets / source.parent.relative_to(self.content)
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
        for spec in definitions:
            if "MaxLightBrightness" in spec and "Light" in anchors:
                self.emitters[kind] = (
                    anchors["Light"],
                    spec["MaxLightBrightness"],
                    spec.get("OuterAngle"),
                )
        used = {key}
        if source.with_name(kind + "_PistonDefinition.def").is_file():
            stages = sorted(
                (p.stem, guid, p)
                for guid, p in files.items()
                if p.stem.startswith(kind + "_S") and p.stem[len(kind) + 2 :].isdigit()
            )
            if not stages or "Pivot" not in anchors:
                raise ValueError(f"Missing piston stages or pivot for {kind}")
            for index, (_, guid, path) in enumerate(stages, 1):
                for piece in self.model(path):
                    self.shafts[piece[0]] = (anchors["Pivot"][1], index / len(stages))
                    yield piece
                used.add(guid)
            self.notes.add(f"{kind} shaft travel shared equally between SDK stages")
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
                delta = _door_position(anchors, label, self.door_open)
                self.notes.add(
                    f"{kind} shown {self.door_open:.0%} open using SDK anchors, independent of route apertures"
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
                rest = self._wheel_anchor(
                    definition,
                    "Wheel Rest Position",
                    "Blocks/BaseDefinitions/WheelCornerModuleBlockModelDefinition.def",
                )
                axle = self._wheel_anchor(
                    driver,
                    "Wheel Attachment Position",
                    "BaseDefinitions/DrivingWheel/DrivingWheelModelComponentDefinition.def",
                )
                yield from self._wheel(wheels[_id(driver["Model"])], rest, axle)

    def _wheel_anchor(self, definition, name, template):
        # An updated dummy can inherit just its name from the base template.
        # Match by SDK key, never by order or the first unnamed position.
        data = definition.get("Dummies", [])
        changes = data.get("Changed", []) if isinstance(data, dict) else data
        names = {}
        for change in changes:
            value = change.get("Value", {})
            label = value.get("Name")
            if not label and change.get("Kind") == "Update":
                if not names:
                    base = _read(self.content / "Templates" / template)["Dummies"]
                    names = {
                        base["Keys"][row["Index"]]: row["Value"].get("Name")
                        for row in base["Changed"]
                        if "Value" in row
                    }
                label = names.get(data["Keys"][change["Index"]])
            if label == name:
                return xyz(value["Transform"]["Transform"]["Position"])
        raise ValueError(f"Missing SDK {name}")

    def _wheel(self, path, position, axle):
        if not (self.steer or self.compression):
            self.notes.add("Wheel positions approximate unloaded suspension at rest")
        else:
            self.notes.add(
                "All wheels posed equally at their attachments, suspension fixed. "
                "Steering and travel limits unverified"
            )
        # A right turn sends local -Z toward +X. The renderer applies the
        # outer rotation to translation too. Undo it on the hub alone so
        # steering pivots the tyre in place instead of orbiting the mount.
        x, y, z = position
        angle = math.radians(self.steer)
        c, s = math.cos(angle), math.sin(angle)
        hub = (x * c + z * s, y + self.compression * 0.25, z * c - x * s)
        delta = tuple(a - b for a, b in zip(hub, axle))
        for mesh, transform, _, slots in self.model(path, delta=delta):
            self.wheel_meshes.add(mesh)
            yield mesh, transform, (0, -self.steer, 0), slots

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
