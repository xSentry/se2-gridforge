"""Synthetic suspension with an asymmetric hub offset, no SDK required."""

import json
import unittest
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from gridforge import Plan
from gridforge._sdk import SDK, xyz
from gridforge.render import _placements, _rotation


class WheelPose(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name) / "GameData/Vanilla"

        def put(name, **values):
            path = base / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({"$Value": values}))

        put(
            "Content/Blocks/Strut_Server.def",
            Guid="00000000-0000-0000-0000-000000000001",
        )
        hub = {"X": -0.75, "Y": 0.25, "Z": 0.5}
        anchor = {
            "Name": "Wheel Rest Position",
            "Transform": {"Transform": {"Position": hub}},
        }
        put(
            "Content/Blocks/Strut_BlockModelDefinition.def",
            Model="body",
            Dummies=[{"Value": anchor}],
        )
        put("Content/Blocks/Strut_SuspensionDefinition.def", WheelPrefab="wheel")
        put("Content/Blocks/Disc_Server.def", Guid="wheel")
        put(
            "Content/Templates/BaseDefinitions/DrivingWheel/DrivingWheelModelComponentDefinition.def",
            Dummies={
                "Keys": ["axle"],
                "Changed": [
                    {"Index": 0, "Value": {"Name": "Wheel Attachment Position"}}
                ],
            },
        )
        position = {"X": 0.625, "Y": 0.125, "Z": 0.125}
        attachment = {"Transform": {"Transform": {"Position": position}}}
        put(
            "Content/Blocks/Disc_ModelComponentDefinition.def",
            Model="tyre",
            Dummies={
                "Keys": ["other", "axle"],
                "Changed": [
                    {
                        "Kind": "Update",
                        "Index": 0,
                        "Value": {"Transform": anchor["Transform"]},
                    },
                    {"Kind": "Update", "Index": 1, "Value": attachment},
                ],
            },
        )
        for folder, name in (("Blocks", "body"), ("Blocks/Wheels", "tyre")):
            root = f"Assets/{folder}/{name}"
            put(root + ".model.meta", AssetID=name)
            put(root + ".fbx.meta", AssetID="source")
            transform = {
                "Rotation": {"X": 90, "Y": 0, "Z": 0},
                "Translation": dict.fromkeys("XYZ", 0.125),
                "Scale": 1,
            }
            put(
                root + ".model",
                GeometryAssets=[
                    {"AssetReference": "source", "Transformations": transform}
                ],
                MaterialAssignments=[],
            )
        self.sdk = SDK(Path(temp.name))
        self.entry = {
            "source": "Blocks/Strut_Server.def",
            "prefab": "00000000-0000-0000-0000-000000000001",
        }

    def test_compression_only_moves_wheel(self):
        fixed, wheel = self.sdk.block("Strut", self.entry)
        self.assertEqual(wheel[0].name, "tyre.fbx")
        self.assertEqual(xyz(wheel[1]["Translation"]), (-1.25, 0.25, 0.5))
        self.sdk.compression = -2
        support, shifted = self.sdk.block("Strut", self.entry)
        self.assertEqual(fixed, support)
        self.assertEqual(xyz(shifted[1]["Translation"]), (-1.25, -0.25, 0.5))
        self.assertEqual(shifted[2], (0, 0, 0))

    @unittest.skipUnless(find_spec("numpy"), "optional render extra")
    def test_turn_preserves_hub_and_source_orientation(self):
        import numpy as np

        self.sdk.compression = 1
        self.sdk.steer = 30
        _, (_, transform, outer, _) = self.sdk.block("Strut", self.entry)
        turn = _rotation(outer)
        # Half a metre from the mesh origin to the fixed attachment point.
        joint = np.asarray(xyz(transform["Translation"])) + [0.5, 0, 0]
        np.testing.assert_allclose(turn @ joint, [-0.75, 0.5, 0.5])
        # -Y rotates to -Z in the source, then 30 degrees toward +X.
        direction = turn @ _rotation(xyz(transform["Rotation"])) @ [0, -1, 0]
        np.testing.assert_allclose(direction, [0.5, 0, -0.866025404])

    @unittest.skipUnless(find_spec("numpy"), "optional render extra")
    def test_vertex_samples_report_other_blocks_and_ignore_own_mount(self):
        import numpy as np

        catalog = self.sdk.content / "synthetic.json"
        row = dict(self.entry, size=[1, 1, 1], min=[0, 0, 0], faces=[])
        catalog.write_text(json.dumps({"Strut": row}))
        rover = Plan("Rover", catalog=catalog, dynamic=True)
        rover.put("Strut", 2, 1, -1, pose="E")
        # Local wheel origin (-5,1,2) cells becomes (-2,1,-5) under E.
        # Two samples of the same block should produce just one warning.
        wall = Plan("Wall", catalog=catalog)
        wall.put("Strut", 0, 2, -6)
        rover.put("Strut", 0, 2, -5)
        rover.put("Strut", 0, 2, -4)
        vertices = np.array(
            [
                [0, 0, 0],
                [0.01, 0, 0],
                [0.25, 0, 0],
                [1.25, -0.5, 0.25],  # own suspension
                [0.375, 0, 0],  # touches the next cell face
            ]
        )
        with patch("gridforge.render._mesh", return_value=[("Test", vertices, None)]):
            list(_placements([rover, wall], self.sdk))
        self.assertEqual(
            self.sdk.wheel_contacts,
            [
                {
                    "root": "Rover",
                    "index": 0,
                    "other_root": "Wall",
                    "other_index": 0,
                    "cell": [0, 2, -6],
                },
                {
                    "root": "Rover",
                    "index": 0,
                    "other_root": "Rover",
                    "other_index": 1,
                    "cell": [0, 2, -5],
                },
            ],
        )
