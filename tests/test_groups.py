"""Synthetic entity aliases, group paths and item attachments."""

import json
import unittest
from hashlib import sha256
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from uuid import UUID

from gridforge._assembly import assemble
from gridforge._categories import categories
from gridforge._equipment import (
    SIDECAR,
    annotations,
    equipment,
    load_annotations,
    payload,
)
from gridforge._outfit import native_metadata
from gridforge._toolbar import command
from gridforge.catalog import checked
from gridforge.export import source
from gridforge.plan import Plan


def entity(**parts):
    return {
        "ObjectBuilders": [
            {"Value": {"$Type": "Test." + name + "ObjectBuilder", **data}}
            for name, data in parts.items()
        ]
    }


class Groups(unittest.TestCase):
    def setUp(self):
        names = [
            "Cockpit150",
            "IonThruster100",
            "HydrogenThruster200",
            "GatlingTurret600",
            "GatlingCannon200",
            "HydrogenTank150",
            "Hull",
            "PistonHead150",
        ]
        cat = checked(
            {
                k: dict(
                    min=[0, 1, 0],
                    size=[1, 1, 1],
                    faces=[],
                    prefab=str(UUID(int=i + 1)),
                    source=k + ".def",
                )
                for i, k in enumerate(names)
            }
        )
        self.plan = Plan("Hull", catalog=cat)
        for i, k in enumerate(names):
            self.plan.put(k, i, 0, 0)
        self.group = dict(
            root="Hull", name="Drives", subgroups=[dict(name="Port", blocks=[1])]
        )

    def build(self, **config):
        children = [
            entity(
                PowerableBlock={"DisplayName": {}},
                BlockToolbarServer={"Tiles": [[None, None]]},
            )
        ]
        children.extend(entity(PowerableBlock={"DisplayName": {}}) for _ in range(4))
        children.extend(
            [
                entity(FunctionalBlock={}, ResourceContainer={}),
                entity(CubeBlock={}),
                entity(FunctionalBlock={}),
            ]
        )
        for child in children:
            child["Definition"] = "test"
        root = entity(
            CubeGridGroupsComponent={"Groups": None},
            CubeGrid={"DisplayName": {"RawText": "Grid"}},
            HierarchyComponent={"Children": [{"Value": v} for v in children]},
        )
        builders = [root]
        with patch("gridforge._toolbar.icon", return_value="test"):
            assemble([self.plan], builders, object(), config)
        return builders, equipment({"Builders": builders, "Roots": 1}, [])

    def test_auto_and_explicit(self):
        self.assertEqual(
            categories(self.plan),
            {
                "Cockpits": [0],
                "Thrusters": [1, 2],
                "Gatlings": [3, 4],
                "Hydrogen Tanks": [5],
            },
        )
        self.assertEqual(self.build(auto_groups=False)[1]["groups"], [])
        _, data = self.build(groups=[dict(root="Hull", name="Thrusters", blocks=[2])])
        by_name = {g["path"][0]: g["members"] for g in data["groups"]}
        self.assertEqual(by_name["Thrusters"], [[0, 2]])
        self.assertEqual(by_name["Other Thrusters"], [[0, 1]])

    def test_nested_target_and_shared_alias(self):
        entries = [
            dict(
                page=1,
                slot=1,
                action="on",
                target={"root": "Hull", "group": ["Drives", "Port"]},
            ),
            dict(page=1, slot=2, action="off", target=["Hull", 1]),
        ]
        devices = [dict(block=["Hull", 0], kind="Cockpit150", toolbar=entries)]
        builders, data = self.build(devices=devices, groups=[self.group])
        self.assertEqual(builders.count(2), 1)
        self.assertEqual(data["toolbar_groups"][0]["group"], ["Drives", "Port"])
        self.assertEqual(data["groups"][1]["members"], [[0, 1]])
        entries[0]["target"]["group"] = "Port"
        with self.assertRaisesRegex(ValueError, "Unknown group"):
            self.build(devices=devices, groups=[self.group])

    def test_invalid_groups(self):
        for bad in (
            dict(blocks=[6]),
            dict(blocks=[-1]),
            dict(blocks=[True]),
            dict(blocks=[1, 1]),
            dict(blocks=[]),
            dict(blocks=[0], name=" "),
            dict(blocks=[1], show_in_terminal=1),
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.build(groups=[dict(root="Hull", name="Test") | bad])
        with self.assertRaisesRegex(ValueError, "Duplicate group"):
            self.build(groups=[self.group, dict(self.group, name="DRIVES")])
        with self.assertRaisesRegex(ValueError, "duplicate member"):
            self.build(groups=[self.group, dict(root="Hull", name="Extra", blocks=[1])])
        with self.assertRaises(ValueError):
            self.build(auto_groups=1)
        with self.assertRaises(ValueError):
            command((entity(Piston={}), entity(Hinge={})), "reverse")
        self.assertEqual(
            command((entity(ResourceContainer={}),), "charge")["Value"]["$Value"],
            "Charge",
        )

    @patch.object(import_module("gridforge.export"), "require_network")
    def test_runtime_uses_occupied_cell(self, _):
        def generate(**kw):
            return source("Ship", [self.plan], "Example", **kw)

        script = generate()
        self.assertIn(
            'TerminalGroup(roots[0], "Thrusters", new Vector3I(1, 0, 0), new Vector3I(2, 0, 0))',
            script,
        )
        self.assertIn("Group_Ship(roots);", script)
        self.assertNotIn("Group_Ship", generate(auto_groups=False))
        builder = generate(target="builder")
        self.assertIn("void Group_Ship(System.Action", builder)
        self.assertIn('collect(0, "Gatlings", new Vector3I[]', builder)
        self.assertNotIn("TerminalGroup(", builder)


class Items(unittest.TestCase):
    def test_native_shape(self):
        spec = ("ammo", {"$Type": "Test.Load", "Projectile": "projectile"}, 10)
        value = {"Projectile": "projectile", "Ammo": 4, "$Type": "Test.Load"}
        result = native_metadata(spec, value)
        self.assertEqual(next(iter(result)), "$Type")
        self.assertEqual(result, native_metadata(spec, {"ammo": 4}))
        for invalid in (
            {"Ammo": 11},
            {"$Type": "Other"},
            {"Projectile": "other"},
            {"extra": 1},
            {"Ammo": True},
        ):
            with self.assertRaises(ValueError):
                native_metadata(spec, value | invalid)

    def test_annotation_integrity(self):
        custom = {"tags": ["one", None, False], "count": 3, "$Type": "opaque"}
        rows = annotations(
            {"devices": [{"block": ["Root", 0], "inventory": [{"custom": custom}]}]},
            [SimpleNamespace(name="Root")],
        )
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            grid = folder / "grid.json.vrb"
            grid.write_bytes(b"synthetic")
            path = folder / SIDECAR
            path.write_text(json.dumps(payload(folder, rows)))
            files = {SIDECAR: sha256(path.read_bytes()).hexdigest()}
            self.assertEqual(load_annotations(folder, files), rows)
            grid.write_bytes(b"other")
            with self.assertRaises(ValueError):
                load_annotations(folder, files)
            path.unlink()
            with self.assertRaises(ValueError):
                load_annotations(folder, files)
        item = dict(Definition="id", Amount=1, MetaData=None)
        block = entity(Inventory={"Items": [item]})
        block["$ObjectId"] = 1
        root = entity(
            CubeGrid={"DisplayName": {}},
            HierarchyComponent={"Children": [{"Value": block}]},
        )
        bundle = {"Builders": [root], "Roots": 1}
        self.assertEqual(equipment(bundle, rows)["items"][0]["custom"], custom)
        for invalid in (rows * 2, [dict(rows[0], stack=1)], [dict(rows[0], grid=True)]):
            with self.assertRaises(ValueError):
                equipment(bundle, invalid)
