"""Synthetic device and joint fixtures. No SE2 installation required."""

import copy
import math
import unittest
from importlib.util import find_spec
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from gridforge._assembly import assemble, clearance, connect
from gridforge._joints import IDENTITY, align, box, overlap, solve
from gridforge._outfit import configure, stock
from gridforge._toolbar import command, toolbar
from gridforge.blueprint import matrix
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
        self.top = entity(MechanicalBlock={})
        self.builders = [grid(self.builder), grid(self.top)]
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
        pos, q = frames["Arm"]
        self.assertLess(math.dist(pos, (6, 6, 4)), 1e-8)
        self.assertLess(math.dist(matrix(q)[0], (0, 1, 0)), 1e-8)
        self.assertLess(math.dist(matrix(q)[1], (-1, 0, 0)), 1e-8)
        self.assertEqual(self.builders[2], 3)
        motor = self.builder["ObjectBuilders"][0]["Value"]
        self.assertEqual(motor["ConnectedEntity"], 2)
        self.assertEqual(self.top["ObjectBuilders"][0]["Value"]["ConnectedEntity"], 3)
        self.assertEqual(self.builders[3], 1)
        self.assertEqual(motor["CurrentPosition"], 0.5)
        with self.assertRaisesRegex(ValueError, "overlap"):
            clearance(
                [self.base, self.head],
                {"Base": ((0, 0, 0), IDENTITY), "Arm": ((2, 3, 4), IDENTITY)},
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
            [dict(self.link, angle=30)],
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


class Articulation(unittest.TestCase):
    def test_pivot_and_oblique_clearance(self):
        part = SimpleNamespace(
            forward="Forward", up="Up", pivot=(0, 0, 0), lower=(0, 0, 0), size=(5, 1, 1)
        )
        turn = (0, 0, math.sin(math.pi / 8), math.cos(math.pi / 8))
        pos, q = align(((0, 0, 0), IDENTITY), part, part, 0, turn)
        self.assertLess(math.dist(pos, (0.5, 0.5 - math.sqrt(0.5), 0)), 1e-8)
        self.assertAlmostEqual(matrix(q)[1][0], math.sqrt(0.5))
        a = box(part, (0, 0, 0), matrix(q))
        self.assertFalse(overlap(a, box(part, (-1, 1, 0), matrix(q))))
        self.assertTrue(overlap(a, box(part, (-0.5, 0.5, 0), matrix(q))))

    def test_degrees(self):

        lib = Mock(content=Path("test"))
        lib.definition.return_value = {"Guid": "top"}
        plan = SimpleNamespace(catalog={"A": {"source": "a"}})
        spec = {"TopPrefab": "top", "Limits": {"X": 0, "Y": 180}}

        def angle(value):
            with patch("gridforge._assembly.definition", return_value=spec):
                return connect(
                    lib,
                    plan,
                    SimpleNamespace(kind="A"),
                    entity(Hinge={}),
                    None,
                    {"angle": value},
                )

        motor, _, turn = angle(30)
        self.assertAlmostEqual(motor["Angle"], math.pi / 6)
        self.assertAlmostEqual(matrix(turn)[1][0], -math.sqrt(3) / 2)
        with self.assertRaises(ValueError):
            angle(181)
        spec["WrapAngle"] = True
        self.assertAlmostEqual(matrix(angle(30)[2])[0][2], -0.5)
        with self.assertRaises(ValueError):
            angle(float("nan"))

    def test_toolbar(self):
        tiles = [[None, None], [None, None]]
        owner = entity(BlockToolbarServer={"Tiles": tiles})
        entry = dict(page=2, slot=1, action="off", target=["Ship", 2])

        def resolve(ref):
            self.assertEqual(ref, ["Ship", 2])
            return "icon", {"Block": 3}, entity(PowerableBlock={})

        toolbar(owner, [entry], resolve)
        self.assertFalse(tiles[1][0]["Action"]["Value"]["$Value"])
        self.assertEqual(tiles[1][0]["Reference"]["Block"], 3)
        for change in (
            {},
            {"slot": 0},
            {"page": True},
            {"page": 1, "action": "reverse"},
            {"page": 1, "action": "Unknown"},
        ):
            with self.assertRaises(ValueError):
                toolbar(owner, [entry | change], resolve)
        self.assertIsNone(tiles[0][0])
        self.assertEqual(
            command(entity(TimerBlock={}), "trigger")["MethodName"], "Trigger"
        )

    @patch("gridforge._outfit.definition")
    def test_cell_metadata(self, definition):
        definition.return_value = dict(
            WhitelistedItems=[], WhitelistedTypes="PresetAll", MaxMass=6, MaxStacks=2
        )
        lib = Mock()
        lib.chain.return_value = [
            dict(
                Guid="a",
                MassPerUnit=3,
                Flags=0,
                DefaultMetaData={
                    "$Type": "Test.ResourceContainerItemMetaData",
                    "FillRatio": 0.3,
                },
            )
        ]

        def load(*rows):
            block = entity(Inventory={"Items": []})
            stock(lib, {"Cell": [1]}, None, "CargoContainer", block, list(rows))
            return block["ObjectBuilders"][0]["Value"]["Items"]

        cell = dict(item="Cell", amount=1, metadata=dict(fill_ratio=0.5))
        result = load(cell, dict(cell, metadata=dict(fill_ratio=0.7)))
        self.assertEqual([x["MetaData"]["FillRatio"] for x in result], [0.5, 0.7])
        for change in (
            dict(amount=2),
            dict(metadata=dict(fill_ratio=2)),
            dict(metadata={"$Type": "Other"}),
        ):
            with self.assertRaises(ValueError):
                load(cell | change)

    @unittest.skipUnless(find_spec("numpy"), "optional render extra")
    def test_shaft_uses_each_local_axis(self):
        import numpy as np

        from gridforge.render import _placements

        transform = dict(
            Rotation=dict(X=0, Y=0, Z=0), Translation=dict(X=0, Y=0.125, Z=0), Scale=1
        )
        sdk = SimpleNamespace(
            shafts={"mesh": (2, 0.5), "tip": (2, 1)},
            wheel_meshes=set(),
            block=lambda *args: [
                (name, transform, (0, 0, 0), {}) for name in ("base", "mesh", "tip")
            ],
        )
        parts = [
            SimpleNamespace(
                kind="Lift",
                origin=np.array([5, 2, 3]),
                hsv=(0, 0, 0),
                rotation=np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]]),
                extension=e,
            )
            for e in [0, 1.5]
        ]
        plan = SimpleNamespace(parts=parts, catalog={"Lift": {}}, progress={})
        data = {
            name: [("piece", np.array([[0, 0, 0], [0, height, 0]]), None)]
            for name, height in (("base", 1.375), ("mesh", 1), ("tip", 1))
        }
        _, middle, tip = list(_placements([plan], sdk, data))
        np.testing.assert_allclose(middle[-1][:, :3], [[5.75, 2, 3], [6.5, 2, 3]])
        np.testing.assert_allclose(tip[-1][:, :3], [[6, 2, 3], [7.5, 2, 3]])


class JointNetworks(unittest.TestCase):
    def setUp(self):
        self.part = SimpleNamespace(
            kind="Motor", forward="Forward", up="Up", pivot=(0, 0, 0)
        )
        self.frames = {0: ((0, 0, 0), IDENTITY)}
        self.lib = Mock(content=Path("fixture"))
        self.lib.definition.return_value = {"Guid": "top"}
        self.plan = SimpleNamespace(catalog={"Motor": {"source": "base.def"}})
        self.spec = {
            "TopPrefab": "top",
            "WrapAngle": True,
            "VerticalOffsetMin": 0,
            "VerticalOffsetMax": 0.1,
        }

    def edge(self, a, b, d, q=IDENTITY):
        return a, b, self.part, self.part, d, q

    def test_closed_chain_and_two_parents(self):
        edges = [
            self.edge(0, 1, 2),
            self.edge(1, 2, 3),
            self.edge(2, 0, -5),
            self.edge(3, 2, 4),
        ]
        for order in (edges, edges[::-1]):
            result = solve(self.frames, order, {0})
            self.assertEqual(
                [result[i][0] for i in range(4)],
                [(0, 0, 0), (0, 2, 0), (0, 5, 0), (0, 1, 0)],
            )

    def test_reverse_path_and_sign_equivalent_quaternions(self):
        turn = (0, 0, 1, 0)
        edges = [self.edge(1, 0, 2, turn), self.edge(1, 0, 2, (0, 0, -1, 0))]
        result = solve(self.frames, edges, {0})
        self.assertEqual(result[1][0], (1, 3, 0))
        self.assertEqual(matrix(result[1][1])[0], (-1, 0, 0))

    def test_inconsistent_position_or_rotation(self):
        for last in (self.edge(1, 0, -1.99), self.edge(1, 0, -2, (0, 0, 1, 0))):
            with self.assertRaisesRegex(ValueError, "Conflicting joint"):
                solve(self.frames, [self.edge(0, 1, 2), last], {0})

    def test_multiple_stationary_parents_and_unanchored_cycle(self):
        old = {**self.frames, 1: ((0, 12, 0), IDENTITY), 2: ((0, 3, 0), IDENTITY)}
        result = solve(old, [self.edge(0, 1, 4), self.edge(2, 1, 1)], {0, 2})
        self.assertEqual(result[1][0], (0, 4, 0))
        with self.assertRaisesRegex(ValueError, "Conflicting joint"):
            solve(old, [self.edge(0, 1, 4), self.edge(2, 1, 2)], {0, 2})
        result = solve(old, [self.edge(1, 2, 1), self.edge(2, 1, -1)], {0})
        self.assertEqual(result[1], old[1])
        self.assertEqual(result[2][0], (0, 13, 0))

    def test_rotated_offset_and_retention(self):
        motor = entity(Hinge={"VerticalOffset": 0.08})
        self.part.up = "Right"
        with patch("gridforge._assembly.definition", return_value=self.spec):
            for options, expected in (
                ({}, 0.32),
                ({"vertical_offset": 0.05}, 0.2),
                ({"vertical_offset": 0}, 0),
            ):
                _, distance, turn = connect(
                    self.lib, self.plan, self.part, motor, None, options, retain=True
                )
                pose = align(self.frames[0], self.part, self.part, distance, turn)
                self.assertAlmostEqual(pose[0][0], expected)
                self.assertAlmostEqual(pose[0][1], 0)
            for value in (True, -0.01, 0.11, float("nan")):
                with self.assertRaises(ValueError):
                    connect(
                        self.lib,
                        self.plan,
                        self.part,
                        motor,
                        None,
                        {"vertical_offset": value},
                    )
            with self.assertRaisesRegex(ValueError, "piston"):
                connect(
                    self.lib,
                    self.plan,
                    self.part,
                    entity(Piston={}),
                    None,
                    {"vertical_offset": 0.01},
                )
