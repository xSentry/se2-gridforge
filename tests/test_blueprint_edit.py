"""Synthetic native bundles. No game, SDK or private fixtures needed."""

import unittest
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from gridforge._edit import Editor, keep_manifest
from gridforge._edit_geometry import transform
from gridforge._equipment import equipment
from gridforge._outfit import component
from gridforge.catalog import checked


def entity(index, **parts):
    return {
        "$ObjectId": index,
        "ObjectBuilders": [
            {"Value": {"$Type": "Test." + name + "ObjectBuilder", **data}}
            for name, data in parts.items()
        ],
    }


class EditTests(unittest.TestCase):
    def setUp(self):
        self.tiles = [
            {"Reference": {"Block": 2, "OccupiedCell": {}}, "Action": {}},
            {
                "Reference": {
                    "GroupName": ["Engines", "Rear"],
                    "Grid": 0,
                    "Valid": True,
                },
                "Action": {},
            },
        ]
        self.group = dict(
            DisplayName="Engines",
            Blocks=[],
            ShowInTerminal=True,
            SubGroups=[
                dict(DisplayName="Rear", Blocks=[2], SubGroups=[], ShowInTerminal=True)
            ],
        )
        self.stacks = [
            dict(Amount=n, Definition=str(n), MetaData=None, Other=123) for n in (1, 2)
        ]
        blocks = []
        rows = []
        for i in range(3):
            block = entity(
                i + 1,
                HierarchyComponent={"Children": []},
                PowerableBlock={"Enabled": True},
                ChildTransformComponent={
                    "TransformWithEulerHint": {
                        "Transform": {"Position": {}, "Orientation": {}}
                    }
                },
                Opaque={"Extra": [i, {"x": False}]},
            )
            if i == 0:
                block["ObjectBuilders"].extend(
                    entity(
                        0,
                        BlockToolbarServer={"Tiles": [self.tiles]},
                        Inventory={"Items": self.stacks},
                    )["ObjectBuilders"]
                )
            rows.append({"Key": str(i), "Value": block})
            blocks.append(
                dict(kind="CargoContainerTest", lower=[i, 0, 0], pose="N", id="id")
            )
        grid = entity(
            0,
            HierarchyComponent={"Children": rows},
            BuildingInfoComponent={},
            CubeGrid={"DisplayName": "Ship"},
            CubeGridGroupsComponent={"Groups": [self.group]},
        )
        self.bundle = {"Roots": 1, "Builders": [grid, 1, 3], "Entities": [0, 1, 2]}
        self.before = deepcopy(self.bundle)
        cat = checked(
            {
                "CargoContainerTest": dict(
                    min=[0, 0, 0],
                    size=[1, 1, 1],
                    faces=[],
                    prefab="00000000-0000-0000-0000-000000000001",
                    source="test.def",
                )
            }
        )
        self.lib = SimpleNamespace(
            costs={"id": 5}, content=Path("."), resolve=lambda *args: ({}, 1)
        )
        self.edit = Editor(
            SimpleNamespace(catalog=cat),
            dict(grids=[dict(blocks=blocks, p=[0] * 3, q=[0, 0, 0, 1])]),
            self.bundle,
            {"$Bundles": {}, "$Value": {"Snapshots": {}}},
            (self.lib, [], None, None),
        )

    def apply(self, **changes):
        self.edit.apply(changes, [])
        self.edit.finish()

    def test_control_and_reuse(self):
        self.apply()
        self.assertEqual(self.bundle, self.before)
        self.assertIn([0, 2, 2, 0, 1, 2, 3], keep_manifest(self.before, self.bundle))

    def test_move_rotated_asymmetric_and_retarget(self):
        self.edit.bridge.catalog["CargoContainerTest"]["size"] = [1, 2, 1]
        self.apply(blocks=[{"move": [0, 2], "pose": "R", "lower": [0, -1, 0]}])
        self.assertEqual(
            transform(self.edit.entities[0, 2])["Position"], dict(X=0, Y=-0.25, Z=0)
        )
        self.assertEqual(
            self.tiles[0]["Reference"]["OccupiedCell"], dict(X=0, Y=-1, Z=0)
        )
        self.assertIn([0, 2, 2, 0, 1, 3], keep_manifest(self.before, self.bundle))

    def test_reject_overlap_disconnect_or_invalid_target(self):
        for x in (0, 4):
            with self.assertRaisesRegex(ValueError, "Overlap|disconnected"):
                self.edit.apply({"blocks": [{"move": [0, 2], "lower": [x, 0, 0]}]}, [])
        for bad in ([0, True], [0, -1], [0, 9], [0, "unknown"]):
            with self.assertRaises(ValueError):
                self.edit.target(bad)

    def test_remove_and_swap_preserve_guid_alias_and_opaque_fields(self):
        self.apply(blocks=[{"remove": [0, 1]}, {"move": [0, 2], "lower": [1, 0, 0]}])
        self.assertEqual(self.bundle["Builders"][2], 2)
        self.assertEqual(self.edit.children[0][1]["Key"], "2")
        self.assertEqual(
            component(self.edit.entities[0, 2], "Opaque")["Extra"], [2, {"x": False}]
        )
        self.assertEqual(equipment(self.bundle, [])["toolbar"][0]["target"], [0, 1])
        self.assertEqual(self.edit.pcu, -5)

    def test_add_and_reference(self):
        fresh = deepcopy(self.before)
        with patch(
            "gridforge.blueprint_write.create_grid",
            return_value=({"$Value": fresh}, [{"id": "id"}]),
        ):
            self.apply(
                blocks=[
                    dict(grid=0, add="new", kind="CargoContainerTest", lower=[3, 0, 0])
                ],
                groups=[dict(grid=0, path="New", members=["new"])],
            )
        self.assertEqual(equipment(self.bundle, [])["groups"][-1]["members"], [[0, 3]])
        self.assertEqual(self.edit.pcu, 5)

    def test_dangling_member(self):
        with self.assertRaisesRegex(ValueError, "removed member"):
            self.apply(blocks=[{"remove": [0, 2]}])

    def test_remove_group_and_clear_slots(self):
        self.apply(
            blocks=[{"remove": [0, 2]}],
            groups=[dict(grid=0, path="Engines", remove=True)],
            toolbar=[dict(block=[0, 0], slot=s, page=1, clear=True) for s in (1, 2)],
        )
        self.assertEqual(self.tiles, [None, None])
        self.assertEqual(self.bundle["Entities"], [0, 1])

    def test_rename_parent_and_keep_child(self):
        self.apply(
            groups=[dict(grid=0, path="Engines", rename="Main", show_in_terminal=False)]
        )
        self.assertEqual(self.tiles[1]["Reference"]["GroupName"], ["Main", "Rear"])
        self.assertFalse(self.group["ShowInTerminal"])

    def test_new_group_members_require_rebinding(self):
        with self.assertRaisesRegex(ValueError, "reassign"):
            self.apply(groups=[dict(grid=0, path=["Engines", "Rear"], members=[1])])

    def test_removal_keeps_stack_annotation(self):
        custom = [dict(grid=0, block=0, stack=1, custom={"a": 3})]
        with patch("gridforge._edit_equipment.item_index", return_value={}):
            notes = self.edit.apply(
                dict(inventory=[dict(block=[0, 0], stack=0, remove=True)]), custom
            )
        self.assertEqual(notes, [dict(grid=0, block=0, stack=0, custom={"a": 3})])
        self.assertEqual(
            self.stacks, [dict(Amount=2, Definition="2", MetaData=None, Other=123)]
        )

    def test_capacity_includes_retained_stacks(self):
        self.lib.chain = lambda name: [
            dict(Guid=name, Type="Item", Flags="Stackable", MassPerUnit=2)
        ]
        with (
            patch(
                "gridforge._edit_equipment.item_index",
                return_value={"a": ["1"], "b": ["2"]},
            ),
            patch("gridforge._edit_equipment.definition", return_value={"MaxMass": 9}),
        ):
            with self.assertRaisesRegex(ValueError, "mass limit"):
                self.apply(inventory=[dict(block=[0, 0], stack=0, amount=3)])
