"""Synthetic sloping pane and header. No SDK files required."""

import json
import unittest
from importlib.util import find_spec
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import UUID

from gridforge import Plan
from gridforge._glazing import Glazing
from gridforge.project import document
from gridforge.render import _placements
from gridforge.review import inspect_project


class GlazingTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.cat = self.folder / "fixture.json"
        shapes = {"WindowSlopeTest": [3, 4, 4], "Header": [2, 1, 3], "Tab": [1, 1, 1]}
        rows = {
            kind: {
                "prefab": str(UUID(int=i)),
                "size": size,
                "min": [0, 0, 0],
                "faces": [],
            }
            for i, (kind, size) in enumerate(shapes.items(), 1)
        }
        self.cat.write_text(json.dumps(rows))

    def roof(self, pose="E", frame="Header"):
        plan = Plan("Roof", catalog=self.cat)
        plan.put("WindowSlopeTest", -4, 0, 7, pose=pose)
        plan.put(frame, 0, 3, 7)
        return plan

    def test_partial_and_separate_grids(self):
        pane = self.roof(frame="Tab")
        check = Glazing([pane])
        self.assertEqual(len(check.pairs), 1)
        self.assertFalse(check.pairs[0][-1])
        a, b = Plan("A", catalog=self.cat), Plan("B", catalog=self.cat)
        a.put("WindowSlopeTest", -4, 0, 7, pose="E")
        b.put("Header", 0, 3, 7)
        self.assertEqual(Glazing([a, b]).report()["pairs"], 0)

    def test_missing_sdk_cannot_silently_pass(self):
        with patch.dict("os.environ", {"GRIDFORGE_SDK": ""}):
            result = self.inspect(self.roof())
            self.assertTrue(self.inspect(self.roof(), required=False)["ok"])
            report = json.loads((self.folder / "review/report.json").read_text())
            self.assertIsNone(report["glazing"]["ok"])
            self.assertIn("SDK", report["glazing"]["skipped"])
        self.assertFalse(result["ok"])
        self.assertIn("SDK", result["first_issue"]["message"])

    def inspect(self, plan, sdk=None, required=True):
        path = self.folder / "roof.json"
        path.write_text(json.dumps(document("Roof", [plan])))
        return inspect_project(
            path, self.folder / "review", catalog=self.cat, sdk=sdk, glazing=required
        )

    @unittest.skipUnless(find_spec("numpy"), "optional mesh projection")
    def test_mirrored_pane_same_box_different_seam(self):
        import numpy as np

        def mesh(kind):
            if kind == "WindowSlopeTest":
                points = [(x, z, z) for x, z in product((0, 3), (0, 4))]
            else:
                points = list(product((0, 2), (0, 1), (0, 3)))
            return [("surface", np.array(points) * 0.25 - 0.125, None)]

        zero = dict.fromkeys("XYZ", 0)
        transform = {"Scale": 1, "Rotation": zero, "Translation": zero}
        wrong, right = self.roof("E"), self.roof("W")
        self.assertEqual(wrong.cells, right.cells)
        self.assertEqual(wrong.parts[0].pivot, (-1, 0, 7))
        self.assertEqual(right.parts[0].pivot, (-4, 0, 9))
        before = wrong.cells.copy()
        with (
            patch("gridforge.render.find_spec", return_value=True),
            patch("gridforge.render.SDK") as sdk,
            patch("gridforge.render._mesh", side_effect=mesh),
        ):
            sdk.return_value.block.side_effect = lambda kind, entry: [
                (kind, transform, (0, 0, 0), {})
            ]
            result = self.inspect(wrong, self.folder, required=False)
            self.assertFalse(result["ok"])
            gap = result["first_issue"]
            self.assertEqual(
                (gap["code"], gap["index"], gap["other_index"]), ("glazing_gap", 0, 1)
            )
            self.assertEqual(gap["at"], (-4, 0, 7))
            self.assertEqual(gap["existing_cell"], (0, 3, 7))
            # The wrong pane ends at the sill. The header starts 0.75 m
            # above it, giving a perpendicular gap of 0.75 / sqrt(2).
            self.assertAlmostEqual(gap["gap_lower_bound_m"], 0.5303)
            self.assertTrue(self.inspect(right, self.folder)["ok"])
            self.assertTrue(self.inspect(self.roof(frame="Tab"), self.folder)["ok"])
            report = json.loads((self.folder / "review/report.json").read_text())
            self.assertEqual(len(report["glazing"]["partial_contacts"]), 1)
            # The renderer consumes a mesh at the first upload, even for
            # composites with several instances of the same source surface.
            sdk.return_value.block.side_effect = lambda kind, entry: (
                [(kind, transform, (0, 0, 0), {})] * 2
            )
            check = Glazing([wrong])
            cache = {}
            for _, path, _, _ in _placements(
                [wrong], sdk.return_value, cache, glazing=check
            ):
                cache.pop(path, None)
            self.assertEqual(len(check.report()["issues"]), 1)
        self.assertEqual(before, wrong.cells)
        self.assertFalse(wrong.progress)
