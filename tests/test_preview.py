import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from gridforge import Plan
from gridforge.preview import locate, preview
from gridforge.project import document, parse


class Preview(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        catalog = self.directory / "fixture.json"
        catalog.write_text(
            json.dumps(
                {
                    "Beam": {
                        "prefab": "00000000-0000-0000-0000-000000000001",
                        "min": [1, -2, 0],
                        "size": [3, 4, 5],
                        "faces": [],
                    }
                }
            )
        )
        self.a = Plan("Frame", catalog=catalog)
        self.b = Plan("Cab", catalog=catalog, dynamic=True)
        self.a.put("Beam", -3, -2, -1, "Amber", "E", progress=0.4)

    def render(self, **kwargs):
        result = preview([self.a, self.b], self.directory, **kwargs)
        self.assertEqual(len(result["files"]), 6)
        self.assertEqual(json.loads(json.dumps(result)), result)
        return json.loads((self.directory / "preview.json").read_text())

    def test_collision_and_cell_lookup(self):
        self.b.put("Beam", 1, 1, 1)
        scene = self.render(highlights=[1, 1])
        self.assertEqual(
            scene["collisions"],
            [{"parts": [0, 1], "lower": [1, 1, 1], "end": [2, 2, 2], "cells": 1}],
        )
        self.assertEqual(scene["parts"][0]["size"], [5, 4, 3])
        self.assertEqual(scene["parts"][0]["progress"], 0.4)
        self.assertTrue(scene["roots"][1]["dynamic"])
        self.assertEqual(scene["parts"][1]["index"], 0)
        self.assertEqual(scene["highlights"], [1])
        point = locate(scene, (1, 1, 1))
        self.assertEqual(point["parts"], [0, 1])
        self.assertEqual(locate(scene, (2, 1, 1))["parts"], [1])
        self.assertEqual(locate(scene, (99, 1, 1))["parts"], [])
        for name, (x, y) in point["centre_px"].items():
            view = scene["views"][name]
            left, top, right, bottom = view["collisions_px"]["0"]
            self.assertAlmostEqual(x, (left + right) / 2, places=2)
            self.assertAlmostEqual(y, (top + bottom) / 2, places=2)
            document = ElementTree.parse(self.directory / f"{name}.svg")
            self.assertIsNotNone(document.find('.//*[@data-collision="0"]'))
            self.assertEqual(
                {
                    tag.attrib["data-part"]
                    for tag in document.findall(".//*[@data-part]")
                },
                {"0", "1"},
            )

    def test_projections_and_cut(self):
        self.b.put("Beam", 2, 1, 1)
        scene = self.render(cut=-1)
        self.assertFalse(scene["collisions"])
        self.assertEqual(scene["bounds"], {"lower": [-3, -2, -1], "end": [5, 5, 6]})
        self.assertEqual(locate(scene, (2, 1, 1))["centre_px"], {})
        # The 5 x 4 x 3 proxy crosses the cut. Only two Y layers remain visible.
        expected = {"front": (5, 2), "top": (5, 3), "side": (3, 2)}
        for name, (w, h) in expected.items():
            view = scene["views"][name]
            self.assertEqual(list(view["boxes_px"]), ["0"])
            x, y, r, b = view["boxes_px"]["0"]
            self.assertAlmostEqual((r - x) / view["px_per_cell"], w, places=3)
            self.assertAlmostEqual((b - y) / view["px_per_cell"], h, places=3)
            self.assertNotIn(
                'data-part="1"', (self.directory / f"{name}.svg").read_text()
            )
        iso = scene["views"]["isometric"]
        x, y, r, b = iso["boxes_px"]["0"]
        self.assertAlmostEqual((r - x) / iso["px_per_cell"], 8 / 2**0.5, places=3)
        self.assertAlmostEqual((b - y) / iso["px_per_cell"], 12 / 6**0.5, places=3)

    def test_occlusion_order_and_repeatability(self):
        # The more distant placement comes last in source order.
        self.b.put("Beam", -3, -2, 2)
        self.render()
        before = {p.name: p.read_bytes() for p in self.directory.iterdir()}
        self.render()
        self.assertEqual(
            before, {p.name: p.read_bytes() for p in self.directory.iterdir()}
        )
        data = ElementTree.parse(self.directory / "front.svg")
        self.assertEqual(data.findall(".//*[@data-part]")[-1].attrib["data-part"], "0")

    def test_embedded_scene(self):
        self.a.name = "</script><script>unexpected()"
        self.render()
        page = (self.directory / "preview.html").read_text(encoding="utf-8")
        self.assertEqual(page.count("</script>"), 1)
        self.assertNotIn("<script src", page)
        raw = page.partition("const scene=")[2].partition(";\n")[0]
        self.assertEqual(json.loads(raw)["roots"][0]["name"], self.a.name)

    def test_rejected_block_maps_back_to_original_row(self):
        layout = document("Test", [self.a])
        blocks = layout["roots"][0]["blocks"]
        blocks.append(dict(blocks[0]))
        with self.assertRaises(ValueError):
            parse(layout, self.a.catalog)
        _, plans, _ = parse(layout, self.a.catalog, allow_overlap=True)
        preview(plans, self.directory)
        scene = json.loads((self.directory / "preview.json").read_text())
        self.assertEqual(scene["collisions"][0]["parts"], [0, 1])
        rejected = scene["parts"][1]
        self.assertEqual(scene["roots"][rejected["root"]]["source_root"], "Frame")
        self.assertEqual(rejected["source_index"], 1)

    def test_input(self):
        for opts in (
            {"cut": -3},
            {"cut": True},
            {"highlights": [1]},
            {"highlights": [-1]},
        ):
            with self.assertRaises(ValueError):
                self.render(**opts)
        with self.assertRaises(ValueError):
            preview([], self.directory)
        self.assertFalse((self.directory / "preview.json").exists())
