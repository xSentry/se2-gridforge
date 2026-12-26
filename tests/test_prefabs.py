"""Synthetic server assets. No saved grid or installed game is needed."""

import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from gridforge._prefabs import instantiate, merge_rows
from gridforge.blueprint import dump
from gridforge.blueprint_write import create_grid, factory, verify_fields
from gridforge.catalog import checked
from gridforge.plan import Plan


def component(name):
    return {"$Type": "Test." + name + "ObjectBuilder"}


def delta(keys, changes, removed=()):
    return {
        "$DeltaEncoded": True,
        "Keys": keys,
        "Removed": list(removed),
        "Changed": changes,
    }


class PrefabTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.game = Path(tmp.name) / "game"
        self.sdk = Path(tmp.name) / "sdk"
        self.assets = self.sdk / "GameData/Vanilla/Assets"
        (self.assets / "Templates").mkdir(parents=True)
        catalog = checked(
            {
                "Motor": {
                    "prefab": "00000000-0000-0000-0000-000000000033",
                    "source": "Blocks/Motor_Server.def",
                    "min": [0, 0, -1],
                    "size": [2, 2, 4],
                    "faces": [],
                }
            }
        )
        self.bridge = SimpleNamespace(
            game=self.game, catalog=catalog, index={"motor": "Motor"}, version="1.2.3.4"
        )
        grid = [
            {"Key": name, "Value": component(name)}
            for name in (
                "HierarchyComponent",
                "WorldTransformComponent",
                "CubeGrid",
                "GridPhysics",
                "BuildingInfoComponent",
            )
        ]
        self.asset(
            "System/Grid/Grid_Server.def",
            {"_entity": {"Definition": "grid", "ObjectBuilders": grid}},
        )
        self.asset("System/Grid/Grid_ServerComposite.def", {"Guid": "grid"})
        self.asset(
            "Templates/Base.def",
            {
                "Guid": "base",
                "_entity": {
                    "ObjectBuilders": [
                        {"Key": "h", "Value": component("HierarchyComponent")},
                        {"Key": "tr", "Value": component("ChildTransformComponent")},
                        {"Key": "model", "Value": None},
                        {
                            "Key": "power",
                            "Value": {
                                **component("PowerableBlock"),
                                "Enabled": True,
                                "PreviewOnly": False,
                            },
                        },
                        {"Key": "old", "Value": None},
                    ]
                },
            },
        )
        rows = delta(
            ["tr", "power", "motor", "h"],
            [
                {
                    "Kind": "Insert",
                    "Index": 2,
                    "Value": {**component("Thruster"), "OverridePower": 0},
                },
                {
                    "Kind": "Update",
                    "Index": 1,
                    "Value": {
                        **component("PowerableBlock"),
                        "DisplayName": {"RawText": "Engine"},
                    },
                },
            ],
            ["old"],
        )
        self.asset(
            "Blocks/Motor_Server.def",
            {
                "Guid": "engine",
                "_entity": {"Definition": "motor", "ObjectBuilders": rows},
            },
            "base",
        )
        self.asset(
            "Blocks/Motor_ServerComposition.def",
            {
                "Guid": "motor",
                "Components": delta(
                    ["tr", "motor", "power", "h"],
                    [{"Kind": "Update", "Index": 2, "Value": {"Definition": "rating"}}],
                ),
            },
        )
        self.asset("Blocks/Rating.def", {"Guid": "rating"}, "cost")
        self.asset("Templates/Cost.def", {"Guid": "cost", "PCU": 35})

    def asset(self, path, data, base=None):
        for root in (self.game, self.sdk):
            file = root / "GameData/Vanilla/Content" / path
            file.parent.mkdir(parents=True, exist_ok=True)
            dump(file, {"$Value": data})
        if base:
            partial = (self.assets / path).with_suffix(".partialdef")
            partial.parent.mkdir(parents=True, exist_ok=True)
            dump(partial, {"$Value": {"BaseDefinition": base}})

    def test_from_scratch(self):
        lib, rows, schema, root = factory(self.bridge, self.sdk)
        plan = Plan("Test", catalog=self.bridge.catalog, dynamic=True)
        plan.put("Motor", 0, 0, 0, "Amber")
        plan.put("Motor", 2, 0, 0, "Steel", "E")
        result, expected = create_grid(
            plan, self.bridge, schema, root, "Test", lib=lib, grid_rows=rows
        )
        grid = {
            x["Key"]: x["Value"]
            for x in result["$Value"]["Builders"][0]["ObjectBuilders"]
        }
        self.assertEqual(grid["BuildingInfoComponent"]["PivotBlock"], "rating")
        self.assertEqual(grid["GridPhysics"]["MotionType"], "Dynamic")
        children = grid["HierarchyComponent"]["Children"]
        a, b = [
            {x["Key"]: x["Value"] for x in child["Value"]["ObjectBuilders"]}
            for child in children
        ]
        self.assertEqual(a["motor"]["OverridePower"], 0)
        self.assertTrue(a["power"]["Enabled"])
        self.assertNotIn("PreviewOnly", a["power"])
        self.assertNotIn("old", a)
        self.assertIsNone(a["model"])
        a["power"]["DisplayName"]["RawText"] = "A"
        self.assertEqual(b["power"]["DisplayName"]["RawText"], "Engine")
        self.assertEqual(sum(lib.costs[row["id"]] for row in expected), 70)
        snap = schema["$Value"]["Snapshots"]
        self.assertEqual(set(snap), {"grid", "motor"})
        self.assertEqual(snap["motor"]["Components"], list(a))
        self.assertEqual(
            snap["motor"]["ObjectBuilders"],
            [v["$Type"] if v else None for v in a.values()],
        )

    def test_sdk_mismatch_and_cycle(self):
        lib, *_ = factory(self.bridge, self.sdk)
        path = lib.content / "Blocks/Motor_Server.def"
        partial = self.assets / "Blocks/Motor_Server.partialdef"
        partial.write_text('{"$Value":{"BaseDefinition":"missing"}}')
        with self.assertRaisesRegex(ValueError, "Missing SDK base"):
            lib.rows(path)
        self.asset("Templates/Cycle.def", {"Guid": "cycle", "_entity": {}}, "cycle")
        lib, *_ = factory(self.bridge, self.sdk)
        with self.assertRaisesRegex(ValueError, "Cyclic"):
            lib.rows(lib.content / "Templates/Cycle.def")
        path.write_text('{"$Value":{}}')
        with self.assertRaisesRegex(ValueError, "disagree"):
            lib.rows(path)

    def test_reject_ambiguous_and_missing_components(self):
        for bad in (
            delta(["a", "a"], []),
            delta(["a"], [{"Kind": "Insert", "Index": -1, "Value": None}]),
            delta(["b"], [{"Kind": "Update", "Index": 0, "Value": None}]),
        ):
            with self.assertRaises(ValueError):
                merge_rows({"a": None}, bad)
        with self.assertRaisesRegex(ValueError, "Missing prefab"):
            instantiate({}, {"Battery": {}})

    def test_verify_nested_defaults(self):
        wanted = {"Inventory": [{"FillRatio": 0.3, "Enabled": True}]}
        verify_fields(
            wanted,
            {"Inventory": [{"FillRatio": 0.30000001, "Enabled": True, "Extra": 0}]},
        )
        for bad in (
            [],
            [{"FillRatio": 0.3}],
            [{"FillRatio": 0.3, "Enabled": 1}],
            [{"FillRatio": 0, "Enabled": True}],
        ):
            with self.assertRaisesRegex(ValueError, "Inventory"):
                verify_fields(wanted, {"Inventory": bad})
