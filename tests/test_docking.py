"""Fictional SDK geometry. The long couplers face along world X."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from gridforge import Plan, PlanError
from gridforge.docking import dock
from gridforge.rotation import DIRECTION


class Docking(unittest.TestCase):
    def definition(self, name, **values):
        (self.folder / (name + ".def")).write_text(json.dumps({"$Value": values}))

    def anchors(self, kind, z, width=0.5):
        rows = []
        for i, depth in enumerate(z):
            point = {"X": 0.125, "Y": 0.125, "Z": depth}
            rows.append(
                {
                    "Value": {
                        "Name": f"Conveyor{i}",
                        "Transform": {
                            "Transform": {
                                "Position": point,
                                "Orientation": {
                                    "X": 0,
                                    "Y": int(depth > 0),
                                    "Z": 0,
                                    "W": int(depth < 0),
                                },
                            }
                        },
                        "Scale": {"X": width, "Y": width, "Z": 0.05},
                    }
                }
            )
        self.definition(
            kind + "_BlockModelDefinition", Model="fake", Dummies={"Changed": rows}
        )

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.folder = self.base / "GameData/Vanilla/Content/Blocks"
        self.folder.mkdir(parents=True)
        (self.base / "GameData/Vanilla/Assets/Blocks").mkdir(parents=True)
        rows = {}
        for i, k in enumerate(
            ("Connector150", "CargoContainer150", "ConveyorStraight250", "Brick"), 1
        ):
            guid = f"00000000-0000-0000-0000-{i:012}"
            self.definition(k + "_Server", Guid=guid)
            rows[k] = {
                "prefab": guid,
                "source": f"Blocks/{k}_Server.def",
                "min": [0, 0, -1] if i == 1 else [0] * 3,
                "size": [2, 2, 4] if i == 1 else [1 if k == "Brick" else 2] * 3,
                "faces": list(DIRECTION),
            }
        self.catalog = self.base / "test.json"
        self.catalog.write_text(json.dumps(rows))
        self.definition("Connector150_ConnectorDefinition", ConnectorSize="test")
        self.anchors("Connector150", [0.625])
        self.anchors("CargoContainer150", [-0.125, 0.375])
        self.anchors("ConveyorStraight250", [-0.125, 0.375])
        self.host = Plan("Base", catalog=self.catalog)
        self.host.put("Connector150", 0, 0, 0, pose="E")
        self.host.put("CargoContainer150", -2, 0, 0, pose="E")
        self.ship = Plan("Boat", catalog=self.catalog, dynamic=True)
        self.ship.put("Connector150", 5, 0, 0, pose="W")
        self.ship.put("ConveyorStraight250", 9, 0, 0, pose="W")
        self.ship.put("CargoContainer150", 11, 0, 0, pose="W")
        self.plans = [self.host, self.ship]

    def check_pair(self, **args):
        options = {"travel": 12, "gap": 1, "sdk": self.base}
        return dock(self.plans, ("Base", 0), ("Boat", 0), **(options | args))

    def test_face_centres_and_straight_runs(self):
        result = self.check_pair()
        self.assertTrue(result["ok"])
        self.assertEqual(result["host"]["face"], [3.5, 0.5, 0.5])
        self.assertEqual(result["visitor"]["face"], [4.5, 0.5, 0.5])
        self.assertEqual(result["host"]["cargo_path"], [0, 1])
        self.assertEqual(result["visitor"]["cargo_path"], [0, 1, 2])
        self.assertEqual(self.check_pair(gap=0)["issues"][0]["code"], "alignment")

    def test_blocker_in_gap_and_in_middle_of_travel(self):
        barrier = Plan("Wall", catalog=self.catalog)
        barrier.put("Brick", 14, 0, 0)
        self.plans.append(barrier)
        self.assertEqual(self.check_pair()["issues"][0]["code"], "approach")
        self.assertTrue(self.check_pair(travel=1)["ok"])
        self.plans.pop()
        fence = Plan("Fence", catalog=self.catalog)
        fence.put("Brick", 4, 1, 0)
        self.plans.append(fence)
        self.assertEqual(self.check_pair()["issues"][0]["code"], "gap")

    def test_wrong_way_and_offset(self):
        other = Plan("Boat", catalog=self.catalog, dynamic=True)
        other.put("Connector150", 5, 0, 1, pose="E")
        self.plans[1] = other
        self.assertEqual(
            [i["code"] for i in self.check_pair()["issues"]],
            ["opposition", "alignment", "unserved"],
        )

    def test_incompatible_or_missing_socket(self):
        self.anchors("ConveyorStraight250", [-0.125, 0.375], 0.25)
        self.assertIn("bore", {i["code"] for i in self.check_pair()["issues"]})
        self.anchors("ConveyorStraight250", [-0.125])
        self.assertIn("dead_end", {i["code"] for i in self.check_pair()["issues"]})

    def test_reject_bad_inputs_and_preserve_layout(self):
        original = (
            self.ship.cells.copy(),
            self.ship.parts.copy(),
            self.ship.progress.copy(),
        )
        with self.assertRaises(PlanError):
            self.ship.put("Connector150", 6, 0, 1, pose="W", progress=0.1)
        for args in ({"travel": 0}, {"gap": -1}, {"gap": True}):
            with self.assertRaises(ValueError):
                self.check_pair(**args)
        self.assertEqual(
            original, (self.ship.cells, self.ship.parts, self.ship.progress)
        )
        self.definition("Connector150_Server", Guid="changed")
        with self.assertRaisesRegex(ValueError, "mismatch"):
            self.check_pair()
