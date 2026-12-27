"""Synthetic fixtures only. No installed assemblies or player data."""

import copy
import math
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from gridforge.blueprint import (
    convert,
    definitions,
    discover,
    display_name,
    dump,
    ensure_title,
    placement,
    project,
    scene,
    select_game,
)
from gridforge.blueprint_write import (
    paint_changes,
    quaternion,
    repair_names,
    verify,
    verify_fields,
)
from gridforge.catalog import checked, fingerprint
from gridforge.project import parse
from gridforge.rotation import POSE

PREFAB = "00000000-0000-0000-0000-000000000003"
COMPOSITE = "00000000-0000-0000-0000-000000000004"


class BlueprintMetadataTests(unittest.TestCase):
    def test_create_and_repair_local_titles(self):
        meta = {"UserInfo": {"Summary": "Example", "Tags": ["ship"]}}
        ensure_title(meta, " Dock ")
        self.assertEqual(meta["UserInfo"]["DisplayName"]["RawText"], "Dock")
        base = meta.pop("BaseMetadata")
        self.assertEqual(base["Title"], "Dock")
        self.assertEqual(base["Description"], "Example")
        self.assertEqual(base["Tags"], ["ship"])
        self.assertEqual(base["Visiblity"], "Private")
        self.assertNotIn("Id", base)
        ensure_title(meta)
        self.assertEqual(meta["BaseMetadata"], base)

    def test_keep_existing_metadata_on_edit(self):
        meta = {
            "BaseMetadata": {"Title": "Current", "Dependencies": ["fixture"]},
            "UserInfo": {"DisplayName": {"RawText": "Old"}},
        }
        original = copy.deepcopy(meta)
        ensure_title(meta)
        self.assertEqual(meta, original)
        self.assertEqual(display_name(meta), "Current")
        ensure_title(meta, "Refit")
        self.assertEqual(meta["UserInfo"]["DisplayName"]["RawText"], "Refit")
        self.assertEqual(
            meta["BaseMetadata"], {"Title": "Refit", "Dependencies": ["fixture"]}
        )
        del meta["UserInfo"]
        ensure_title(meta, "New")
        self.assertEqual(display_name(meta), "New")
        with self.assertRaises(ValueError):
            ensure_title(meta, "  ")


class BlueprintTests(unittest.TestCase):
    def setUp(self):
        self.cat = checked(
            {
                "Odd ": {
                    "min": [-2, 1, -1],
                    "size": [4, 2, 7],
                    "faces": [],
                    "prefab": PREFAB,
                    "source": "Blocks/Odd _Server.def",
                }
            }
        )
        self.cat.build = "1.0.0.1"
        self.block = {
            "id": COMPOSITE,
            "p": [1, -1, 2],
            "q": [0, -math.sqrt(0.5), 0, math.sqrt(0.5)],
            "hsv": [0.47, 0.2, 0.3, 1],
            "progress": 0.5,
        }
        self.data = {
            "roots": 1,
            "build": self.cat.build,
            "catalogue": fingerprint(self.cat),
            "grids": [
                {
                    "id": PREFAB,
                    "motion": "Dynamic",
                    "p": [1, 2, 3],
                    "q": [0, 0, 0, 1],
                    "blocks": [self.block],
                }
            ],
        }
        self.index = {COMPOSITE: "Odd "}

    def test_asymmetric_negative_pivot(self):
        # East rotates (x,y,z) to (-z,y,x). Local Z spans -1 through 5.
        self.assertEqual(
            placement(self.block, self.cat["Odd "]), {"pose": "E", "lower": [-1, -3, 6]}
        )
        convert(self.data, self.cat, self.index, {})
        layout = project(self.data, self.cat)
        plan = parse(layout, self.cat)[1][0]
        self.assertEqual(plan.parts[0].pivot, (4, -4, 8))
        self.assertEqual(plan.parts[0].size, (7, 2, 4))
        self.assertEqual(plan.progress, {0: 0.5})
        before = copy.deepcopy((plan.cells, plan.progress, plan.parts))
        with self.assertRaises(ValueError):
            plan.put("Odd ", -1, -3, 6, pose="E", progress=0.9)
        self.assertEqual(before, (plan.cells, plan.progress, plan.parts))

    def test_all_poses_and_opposite_quaternions(self):
        for name, (_, _, axes) in POSE.items():
            q = quaternion(axes)
            for sign in (-1, 1):
                self.block["q"] = [sign * x for x in q]
                self.assertEqual(placement(self.block, self.cat["Odd "])["pose"], name)

    def test_non_cardinal_and_fractional_preserved(self):
        for change in (
            {"p": [0.125, 0, 0]},
            {"q": [0, math.sin(0.2), 0, math.cos(0.2)]},
        ):
            block = dict(self.block, **change)
            self.data["grids"][0]["blocks"] = [block]
            report = convert(self.data, self.cat, self.index, {})
            self.assertEqual(sum(report["issues"].values()), 1)
            self.assertNotIn("lower", block)
            with self.assertRaises(ValueError):
                project(self.data, self.cat)

    def test_unknown_is_not_geometry(self):
        before = copy.deepcopy(self.block)
        report = convert(self.data, self.cat, {}, {COMPOSITE: ["Blocks/Other.def"]})
        self.assertEqual(report["unknown"][0]["sources"], ["Blocks/Other.def"])
        self.assertEqual(self.block, dict(before, kind=None))
        with self.assertRaisesRegex(ValueError, "Unknown block"):
            project(self.data, self.cat)

    def test_transform_and_native_colour(self):
        try:
            import numpy as np
        except ImportError:
            self.skipTest("optional renderer")
        convert(self.data, self.cat, self.index, {})
        self.data["grids"][0]["q"] = [0, 0, 1, 0]
        part = scene(self.data, self.cat)[0].parts[0]
        np.testing.assert_allclose(part.origin, [0, 3, 5])
        self.assertEqual(part.hsv, [0.47, 0.2, 0.3])
        aligned = scene(self.data, self.cat, [0, 0])[0].parts[0]
        np.testing.assert_allclose(aligned.rotation, np.eye(3), atol=1e-6)

    def test_duplicate_changed_and_missing_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Blocks").mkdir()
            (root / "Armors").mkdir()
            self.assertEqual(definitions(root, self.cat)[2], ["Odd "])
            server = {"$Value": {"Guid": PREFAB, "_entity": {"Definition": COMPOSITE}}}
            dump(root / "Blocks/Odd _Server.def", server)
            self.assertEqual(definitions(root, self.cat)[0], self.index)
            self.cat["Odd "]["prefab"] = COMPOSITE
            self.assertEqual(definitions(root, self.cat)[2], ["Odd "])
            self.cat["Another"] = dict(
                self.cat["Odd "], source="Armors/Another_Server.def"
            )
            self.cat["Odd "]["prefab"] = PREFAB
            server["$Value"]["Guid"] = COMPOSITE
            dump(root / "Armors/Another_Server.def", server)
            with self.assertRaisesRegex(ValueError, "Ambiguous"):
                definitions(root, self.cat)

    def test_listing_and_build(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "grid.json.vrb").touch()
            (root / "snapshot.vrb").touch()
            self.assertEqual(len(discover([root, root])), 1)
            with patch("gridforge.installation.game_version", side_effect=lambda x: x):
                choices = ["4.2.0.14", "4.1.1.97"]
                self.assertEqual(select_game(choices, {}), choices[1])
                self.assertEqual(
                    select_game(choices, {"GameVersion": 4002000}), choices[0]
                )
                with self.assertRaises(ValueError):
                    select_game(choices, {"GameVersion": 5000000})

    def test_paint_rejects_other_mutations(self):
        convert(self.data, self.cat, self.index, {})
        original = copy.deepcopy(self.data)
        self.block["hsv"] = [0.2, 0.7, 0.8, 1]
        self.assertEqual(
            paint_changes(self.data, copy.deepcopy(original)),
            {"0/0": self.block["hsv"]},
        )
        with self.assertRaises(ValueError):
            verify(self.data, original)
        self.block["p"][2] = 3
        with self.assertRaises(ValueError):
            paint_changes(self.data, copy.deepcopy(original))
        self.block["hsv"][0] = float("nan")
        with self.assertRaises(ValueError):
            paint_changes(self.data, original)

    def test_create_uses_schemas_only(self):

        from gridforge.blueprint_write import create_grid
        from gridforge.plan import Plan

        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp)
            folder = game / "GameData/Vanilla/Content/Blocks"
            folder.mkdir(parents=True)
            keys = ["transform", "hierarchy", "block"]
            dump(
                folder / "Odd _ServerComposition.def",
                {
                    "$Value": {
                        "Guid": COMPOSITE,
                        "Components": {
                            "Keys": keys,
                            "Changed": [{"Index": 2, "Value": {"Definition": "pivot"}}],
                        },
                    }
                },
            )
            bridge = SimpleNamespace(index=self.index, catalog=self.cat, game=game)
            plan = Plan("Synthetic", catalog=self.cat)
            plan.put("Odd ", -1, -3, 6, pose="E")
            names = [
                "Test.ChildTransformComponentObjectBuilder",
                "Test.HierarchyComponentObjectBuilder",
                "Test.CubeBlockObjectBuilder",
            ]
            specs = {
                PREFAB: {
                    "Components": ["h", "world", "grid", "physics", "building"],
                    "ObjectBuilders": [
                        names[1],
                        "Test.WorldTransformComponentObjectBuilder",
                        "Test.CubeGridObjectBuilder",
                        "Test.GridPhysicsObjectBuilder",
                        "Test.BuildingInfoComponentObjectBuilder",
                    ],
                },
                COMPOSITE: {"Components": keys, "ObjectBuilders": names},
                "unused": {},
            }
            schema = {"$Bundles": {}, "$Value": {"Snapshots": specs}}
            out, expected = create_grid(plan, bridge, schema, PREFAB, "Synthetic")
            grid = out["$Value"]["Builders"][0]
            self.assertEqual(grid["DebugName"], "Grid_ServerComposite")
            block = grid["ObjectBuilders"][0]["Value"]["Children"][0]["Value"]
            self.assertEqual(block["DebugName"], "Odd _ServerComposition")
            with self.assertRaisesRegex(ValueError, "DebugName"):
                verify_fields(block, dict(block, DebugName=None))
            self.assertEqual(expected[0]["p"], [1, -1, 2])
            self.assertEqual(out["$Value"]["Entities"], [0])
            self.assertNotIn("unused", schema["$Value"]["Snapshots"])
            names[2] = "Test.FunctionalBlockObjectBuilder"
            with self.assertRaisesRegex(ValueError, "structural"):
                create_grid(plan, bridge, schema, PREFAB, "Synthetic")

    def test_repair_only_missing_native_names_across_grids(self):
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp)
            path = game / "GameData/Vanilla/Content/System/Grid/Grid_Server.def"
            path.parent.mkdir(parents=True)
            dump(path, {"$Value": {"_entity": {"Definition": PREFAB}}})
            bridge = SimpleNamespace(game=game, index=self.index)
            grids = self.data["grids"]
            grids[0]["blocks"] = [self.block] * 678
            grids.append({"id": "unknown", "blocks": [{"id": "unknown"}, self.block]})
            names = {f"0/{i}": None for i in range(678)}
            names.update({"0": "", "1": "Custom", "1/0": "Keep", "1/1": " "})
            repairs = repair_names(self.data, names, bridge)
            self.assertEqual(len(repairs), 680)
            self.assertEqual(repairs["0"], "Grid_ServerComposite")
            for i in range(678):
                self.assertEqual(repairs[f"0/{i}"], "Odd _ServerComposition")
            self.assertEqual(repairs["1/1"], "Odd _ServerComposition")
            self.assertEqual(repair_names(self.data, names | repairs, bridge), {})
            for key in ("1", "1/0"):
                with self.assertRaisesRegex(ValueError, "DebugName"):
                    repair_names(self.data, names | {key: None}, bridge)

    def test_incomplete_pair_leaves_no_import(self):
        from gridforge.blueprint import Bridge

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "grid.json.vrb").write_bytes(b"synthetic")
            bridge = Bridge.__new__(Bridge)
            bridge.version = "4.1.1.1"
            bridge.cmd = []
            with self.assertRaisesRegex(ValueError, "snapshot"):
                bridge.load(root, root / "out")
            self.assertEqual([p.name for p in root.iterdir()], ["grid.json.vrb"])
