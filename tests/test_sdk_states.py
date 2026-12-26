"""Synthetic motion and tiling checks. No SDK, GPU or game required."""

import unittest
from importlib.util import find_spec

from gridforge._sdk import SDK, _door_position, _tile


class DoorTravel(unittest.TestCase):
    def test_interpolate_each_panel_in_its_local_frame(self):
        points = {
            "AClosed": (4, 1, 0),
            "AOpen": (0, 1, 0),
            "BClosed": (-8, 1, 2),
            "BOpen": (0, 2, 0),
        }
        self.assertEqual(_door_position(points, "A", 0), (4, 1, 0))
        self.assertEqual(_door_position(points, "A", 0.25), (3, 1, 0))
        self.assertEqual(_door_position(points, "B", 0.25), (-6, 1.25, 1.5))
        self.assertEqual(_door_position(points, "B", 1), (0, 2, 0))
        del points["AOpen"]
        with self.assertRaisesRegex(ValueError, "open position"):
            _door_position(points, "A", 1)
        self.assertEqual(_door_position(points, "A", 0), (4, 1, 0))


@unittest.skipUnless(find_spec("PIL"), "optional render extra")
class ArmorTiling(unittest.TestCase):
    def test_assemble_repeat_and_transform_tangent_normals(self):
        from PIL import Image

        key = "Sample_Standard"
        spec = {
            "TileSize": {"X": 4, "Y": 1},
            "TilesCount": {"X": 2, "Y": 2},
            "MaterialInstances": [{"Value": "a"}, {"Value": "b"}],
            "Tiles": [
                {"Value": {"MaterialIndex": index, "Transform": transform}}
                for index, transform in [
                    (0, "NoTransform"),
                    (1, "Mirrored"),
                    (0, "Rotated"),
                    (1, "RotatedMirrored"),
                ]
            ],
        }
        sdk = SDK.__new__(SDK)
        sdk.armor_tiles = {key: spec}
        sdk.textures = {"one": "first", "two": "second"}
        channel = "NormalRoughnessTexture"
        sdk.materials = {"a": {channel: "{G}one"}, "b": {channel: "{G}two"}}

        def decode(path, limit):
            self.assertEqual(limit, 512)
            image = Image.new("RGBA", (3, 2))
            image.putdata(
                [
                    (x, y, 9 if path == "first" else 10, 17)
                    for y in (40, 60)
                    for x in (11, 12, 13)
                ]
            )
            return image

        self.assertEqual(sdk.armor_period(key), (8, 2))
        atlas = sdk.armor_atlas(key, channel, 512, decode)
        self.assertEqual(atlas.size, (6, 4))
        self.assertEqual(atlas.getpixel((0, 0)), (11, 40, 9, 17))
        self.assertEqual(atlas.getpixel((3, 0)), (242, 40, 10, 17))
        self.assertEqual(atlas.getpixel((0, 2)), (242, 195, 9, 17))
        self.assertEqual(atlas.getpixel((3, 2)), (11, 195, 10, 17))
        self.assertEqual(
            _tile(atlas, "Mirrored", False).getpixel((5, 0)), (11, 40, 9, 17)
        )
        with self.assertRaisesRegex(ValueError, "transform"):
            _tile(atlas, "Unknown", True)
        spec["Tiles"][0]["Value"]["MaterialIndex"] = -1
        with self.assertRaisesRegex(ValueError, "material index"):
            sdk.armor_atlas(key, channel, 512, decode)
        spec["Tiles"].pop()
        with self.assertRaisesRegex(ValueError, "dimensions"):
            sdk.armor_atlas(key, channel, 512, decode)
