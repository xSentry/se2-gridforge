"""Synthetic device and joint fixtures. No SE2 installation required."""

import copy
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from gridforge._assembly import assemble, clearance
from gridforge._outfit import configure, stock
from gridforge.blueprint_write import verify_fields
from gridforge.catalog import checked
from gridforge.plan import Plan


def entity(**components):
    return {
        "ObjectBuilders": [
            {"Value": {"$Type": "Test." + name + "ObjectBuilder", **row}}
            for name, row in components.items()
        ]
    }


def grid(*blocks):
    return entity(HierarchyComponent={"Children": [{"Value": v} for v in blocks]})


class Devices(unittest.TestCase):
    def test_controls(self):
        block = entity(Light={}, PowerableBlock={})
        configure(
            block,
            {"color": [1, 0.25, 0], "brightness": 72, "name": "Bay", "enabled": False},
        )
        light, power = [r["Value"] for r in block["ObjectBuilders"]]
        self.assertEqual(light["LightColor"], {"X": 1, "Y": 0.25, "Z": 0, "W": 1})
        self.assertFalse(power["Enabled"])
        self.assertEqual(power["DisplayName"], {"RawText": "Bay"})
        for settings in (
            {"enabled": 1},
            {"override_power": 0.3},
            {"brightness": float("nan")},
            {"color": [1, 0, 2]},
            {"Owner": 1},
            {"name": " "},
        ):
            with self.subTest(settings=settings), self.assertRaises(ValueError):
                configure(block, settings)

    def test_resource_default(self):
        cell = {"$Type": "Test.ResourceContainerItemMetaData", "FillRatio": 0.1}
        block = entity(
            ResourceContainerInventory={}, Inventory={"Items": [{"MetaData": cell}]}
        )
        old = copy.deepcopy(block)
        configure(block, {"fill_ratio": 0.75})
        self.assertEqual(cell["FillRatio"], 0.75)
        with self.assertRaisesRegex(ValueError, "FillRatio"):
            verify_fields(block, old)
        with self.assertRaises(ValueError):
            configure(block, {"fill_ratio": -0.1})

    @patch("gridforge._outfit.definition")
    def test_stock(self, definition):
        lib = Mock()
        lib.chain.return_value = [
            {"Guid": "a", "Flags": "Stackable", "Type": "Item", "MassPerUnit": 3}
        ]
        limits = {
            "MaxMass": 9,
            "MaxStacks": None,
            "WhitelistedTypes": "Item",
            "WhitelistedItems": ["a"],
        }
        definition.return_value = limits
        stacks = [{"item": "A", "amount": 3}]

        def load(rows):
            inventory = entity(Inventory={"Items": []})
            stock(lib, {"A": [1], "B": [1, 2]}, None, "Test", inventory, rows)
            return inventory["ObjectBuilders"][0]["Value"]["Items"]

        self.assertEqual(
            load(stacks), [{"Definition": "a", "Amount": 3, "MetaData": None}]
        )
        for rows in (
            stacks * 2,
            [{"item": "A", "amount": 4}],
            [{"item": "a", "amount": 1}],
            [{"item": "B", "amount": 1}],
            [{"item": "A", "amount": True}],
        ):
            with self.assertRaises(ValueError):
                load(rows)
        limits.update(WhitelistedItems=["other"])
        with self.assertRaisesRegex(ValueError, "rejects"):
            load(stacks)
        limits.update(WhitelistedItems=["a"], MaxStacks=0)
        with self.assertRaisesRegex(ValueError, "stacks"):
            load(stacks)


class Assembly(unittest.TestCase):
    def setUp(self):
        cat = checked(
            {
                "Odd": {
                    "min": [0, 0, 0],
                    "size": [1, 3, 2],
                    "faces": [],
                    "source": "Odd.def",
                    "prefab": "00000000-0000-0000-0000-000000000001",
                },
                "Top": {
                    "min": [0, 0, 0],
                    "size": [1, 1, 1],
                    "faces": [],
                    "source": "Top.def",
                    "prefab": "00000000-0000-0000-0000-000000000002",
                },
            }
        )
        self.base = Plan("Base", catalog=cat)
        self.head = Plan("Arm", catalog=cat, dynamic=True)
        self.base.put("Odd", 3, 5, 7, pose="R")
        self.head.put("Top", 1, 2, 3)
        self.lib = Mock(content=Path("fixture"))
        self.lib.definition.return_value = {"Guid": "top"}
        self.link = {"base": ["Base", 0], "head": ["Arm", 0], "extension": 0.5}
        self.builder = entity(Piston={})
        self.builders = [grid(self.builder), grid(entity())]
        self.spec = {
            "TopPrefab": "top",
            "DistanceMin": 0,
            "DistanceMax": 1,
            "ForceMax": 5,
        }

    def run_config(self, **config):
        with patch("gridforge._assembly.definition", return_value=self.spec):
            return assemble([self.base, self.head], self.builders, self.lib, config)

    def test_rotated_joint(self):
        frames = self.run_config(links=[self.link])
        # Local +Y points right, local +X points down. Advance 3+2 cells.
        self.assertEqual(frames["Arm"], ((6, 6, 4), (2, -1, 3)))
        self.assertEqual(self.builders[2], 3)
        motor = self.builder["ObjectBuilders"][0]["Value"]
        self.assertEqual(motor["ConnectedEntity"], 2)
        self.assertEqual(motor["CurrentPosition"], 0.5)
        with self.assertRaisesRegex(ValueError, "overlap"):
            clearance(
                [self.base, self.head],
                {"Base": ((0, 0, 0), (1, 2, 3)), "Arm": ((2, 3, 4), (1, 2, 3))},
                set(),
            )

    def test_reject_invalid_assemblies(self):
        before = copy.deepcopy(self.base.cells)
        for links in (
            [],
            [self.link] * 2,
            [dict(self.link, head=["Base", 0])],
            [dict(self.link, force=6)],
            [dict(self.link, extension=0.1)],
            [dict(self.link, base=["Base", -1])],
        ):
            with self.subTest(links=links), self.assertRaises(ValueError):
                self.run_config(links=links)
        self.spec["TopPrefab"] = "other"
        with self.assertRaisesRegex(ValueError, "Incompatible"):
            self.run_config(links=[self.link])
        self.assertEqual(before, self.base.cells)
        self.assertFalse(self.base.progress)

    def test_guard_device_identity(self):
        with self.assertRaisesRegex(ValueError, "mismatched"):
            self.run_config(
                devices=[
                    {
                        "block": ["Base", 0],
                        "kind": "Other",
                        "settings": {"enabled": True},
                    }
                ]
            )
