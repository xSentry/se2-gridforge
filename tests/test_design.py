"""Reproducible shape comparisons and a synthetic SDK. No game files."""

import json
import os
import runpy
import struct
import unittest
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from gridforge import Plan, PlanError
from gridforge._sdk import SDK
from gridforge.comparison import compare
from gridforge.engineering import analyze
from gridforge.render import _camera, _dds, _lamps, _perspective, _placements, render

NUMPY = find_spec("numpy") is not None
ROOT = Path(__file__).resolve().parents[1]


class Design(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.cat = self.base / "fixture.json"
        self.output = self.base / "board.png"
        self.row = {
            "prefab": "00000000-0000-0000-0000-000000000001",
            "size": [2, 1, 3],
            "min": [1, 0, -1],
            "faces": [],
            "source": "Blocks/Rib_Server.def",
        }
        self.cat.write_text(json.dumps({"Rib": self.row}))
        self.block = {"kind": "Rib", "x": 0, "y": 0, "z": 0, "paint": "Amber"}
        self.a = self.project("One", [self.block])

    def project(self, name, blocks):
        path = self.base / (name + ".json")
        path.write_text(json.dumps({"name": name, "blocks": blocks}))
        return path

    def test_compare_translation_repaint_depth_and_rotation(self):
        b = self.project("Two", [dict(self.block, x=5, y=-2, z=20, paint="Steel")])
        c = self.project("Three", [self.block, dict(self.block, z=3, paint="Red")])
        d = self.project("Four", [dict(self.block, pose="E")])
        paths = [self.a, b, c, d]
        result = compare(paths, self.output, catalog=self.cat)
        self.assertEqual(
            [r["name"] for r in result["rows"]], ["One", "Two", "Three", "Four"]
        )
        _, two, three, four = [r["views"] for r in result["rows"]]
        self.assertEqual([v["same_silhouette_as"] for v in two.values()], [1] * 3)
        self.assertEqual(
            three["front"],
            {"visible_cells_by_paint": {"Amber": 2}, "same_silhouette_as": 1},
        )
        self.assertEqual(three["top"]["visible_cells_by_paint"], {"Red": 6, "Amber": 6})
        self.assertIsNone(three["side"]["same_silhouette_as"])
        self.assertEqual(four["front"]["visible_cells_by_paint"], {"Amber": 3})
        other = self.base / "other.png"
        compare(paths, other, catalog=self.cat)
        self.assertEqual(self.output.read_bytes(), other.read_bytes())
        with self.assertRaises(FileExistsError):
            compare([self.a], self.a, catalog=self.cat)

    def test_filter_keeps_geometry_validation(self):
        root = {"name": "Bay", "blocks": [self.block]}
        other = {"name": "Pod", "blocks": [dict(self.block, x=8)]}
        layout = {"name": "Pair", "roots": [root, other]}
        self.a.write_text(json.dumps(layout))
        for key in ["pod", "Pod"]:
            with self.subTest(key=key):
                if key == "pod":
                    with self.assertRaises(ValueError):
                        compare([self.a], self.output, catalog=self.cat, root=key)
                else:
                    result = compare([self.a], self.output, catalog=self.cat, root=key)
                    self.assertEqual(result["rows"][0]["size_cells"], [2, 1, 3])
        other["blocks"] = [self.block]
        self.a.write_text(json.dumps(layout))
        with self.assertRaises(PlanError):
            compare([self.a], self.base / "bad.png", catalog=self.cat, root="Pod")

    def sdk(self):
        base = self.base / "GameData/Vanilla"

        def put(name, **values):
            p = base / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps({"$Value": values}))

        put("Content/Blocks/Rib_Server.def", Guid=self.row["prefab"])
        put("Content/Blocks/Rib_BlockModelDefinition.def", Model="{G}model")
        put("Assets/Blocks/Body.model.meta", AssetID="model")
        put("Assets/Blocks/Other.fbx.meta", AssetID="mesh")
        zero = {"X": 0, "Y": 0, "Z": 0}
        transform = {"Translation": dict(zero, X=0.25), "Rotation": zero, "Scale": 1}
        put(
            "Assets/Blocks/Body.model",
            GeometryAssets=[
                {"AssetReference": "{G}mesh", "Transformations": transform}
            ],
            MaterialAssignments=[
                {"MaterialName": "Plate", "MaterialReference": "surface"}
            ],
        )
        return SDK(self.base)

    def test_sdk_identity_and_camera_errors(self):
        sdk = self.sdk()
        (model,) = sdk.block("Rib", self.row)
        self.assertEqual(model[0].name, "Other.fbx")
        self.assertEqual(model[3], {"Plate": "surface"})
        for change in ({"source": "../Rib_Server.def"}, {"prefab": "wrong"}):
            with self.assertRaises(ValueError):
                list(sdk.block("Rib", {**self.row, **change}))
        for args in [
            {"views": [(0, 91)]},
            {"look": [0] * 6},
            {"look": [[0, 0, 1, 0, 0, 0], [1] * 6]},
            {"look": [[0, 0, 1, 0, 0, 0]] * 33},
            {"look": [[0, 0, 1, 0, 0, 0]], "views": [(0, 0)]},
            {"width": -1},
            {"root": "Other"},
            {"finish": "unknown"},
        ]:
            with self.assertRaises(ValueError):
                render(self.a, self.output, catalog=self.cat, sdk=self.base, **args)
        self.assertFalse(self.output.exists())

    def test_posed_lamp_and_render_limits(self):
        sdk = self.sdk()
        p = Plan("Light", catalog=self.cat)
        p.put("Rib", 10, 2, -3, pose="E")
        sdk.emitters["Rib"] = ((0.25, 0, -0.5), 150, None)
        [(point, beam)] = _lamps(sdk, [p])
        self.assertEqual(point, (3.25, 0.5, -0.75, 1.5))
        self.assertEqual(beam, (1, 0, 0, -1))
        for args in (
            {"steer": 61},
            {"compression": -11},
            {"door_open": 1.1},
            {"sun": (0, float("nan"))},
            {"sun": (float("inf"), 5)},
        ):
            with self.subTest(args=args), self.assertRaises(ValueError):
                render(self.a, self.output, catalog=self.cat, sdk=self.base, **args)
        self.assertFalse(self.output.exists())

    @unittest.skipUnless(NUMPY, "optional render extra")
    def test_composite_alignment_preserves_shape(self):
        import numpy as np

        p = Plan("Test", catalog=self.cat)
        p.put("Rib", 0, 0, 0, pose="E")
        # An off-centre triangle spans the full asymmetric local bounds.
        xyz = np.array([[10, 20, 30], [10.5, 20, 30], [10, 20.25, 30.75]])
        zero = dict.fromkeys("XYZ", 0)
        transform = {"Scale": 1, "Rotation": zero, "Translation": zero}
        sdk = self.sdk()
        with (
            patch.object(
                sdk, "block", return_value=[("surface", transform, (0, 0, 0), "skin")]
            ),
            patch("gridforge.render._mesh", return_value=[("Plate", xyz, None)]),
        ):
            ((_, _, _, instances),) = list(_placements([p], sdk))
        vertices = xyz @ instances[0, 6:].reshape(3, 3) + instances[0, :3]
        np.testing.assert_allclose(
            vertices,
            [[0.625, -0.125, -0.125], [0.625, -0.125, 0.375], [-0.125, 0.125, -0.125]],
        )

    @unittest.skipUnless(find_spec("PIL"), "optional texture decoder")
    def test_bc7_mip_selection_and_truncated_header(self):
        file = self.base / "synthetic.dds"
        file.write_bytes(b"DDS ")
        with self.assertRaises(ValueError):
            _dds(file, 4)
        header = bytearray(148)
        struct.pack_into("<4sIIIIIII", header, 0, b"DDS ", 124, 0xA1007, 8, 8, 64, 0, 2)
        struct.pack_into("<II4s", header, 76, 32, 4, b"DX10")
        struct.pack_into("<IIIII", header, 128, 98, 3, 0, 1, 0)
        file.write_bytes(header + b"\x00" * 80)
        self.assertEqual(_dds(file, 4).size, (4, 4))
        self.assertEqual(_dds(file, 8).size, (8, 8))

    @unittest.skipUnless(NUMPY, "optional render extra")
    def test_rotated_sdk_pivot_and_camera(self):
        import numpy as np

        p = Plan("Test", catalog=self.cat)
        p.put("Rib", 10, 2, -3, pose="E")
        before = dict(p.cells)
        with self.assertRaises(PlanError):
            p.put("Rib", 11, 2, -2, progress=0.5)
        self.assertEqual(p.cells, before)
        self.assertFalse(p.progress)
        with patch("gridforge.render._mesh", return_value=[("Plate", None, None)]):
            ((_, _, _, instances),) = list(_placements([p], self.sdk()))
        # E takes local (x,y,z) to (-z,y,x). The local Z interval
        # [-1,1] and X interval [1,2] imply pivot (11,2,-4).
        np.testing.assert_allclose(instances[0, :3], [2.75, 0.5, -0.75])
        np.testing.assert_allclose(
            [1, 2, 3] @ instances[0, 6:].reshape(3, 3), [-3, 2, 1]
        )
        box = np.array([[-1, -1, -1], [1, 1, 1]])
        for pitch in (-90, 0, 90):
            camera, _ = _camera(box, 0, pitch, 1)
            self.assertTrue(np.all(abs(box @ camera[:3, :3].T) < 1))
        camera, eye = _perspective([0, 6, -8, 0, 6, 0], 1.5)
        np.testing.assert_allclose(eye, [0, 1.5, -2])
        target = camera @ [0, 1.5, 0, 1]
        np.testing.assert_allclose(target[:2], [0, 0])
        self.assertGreater(target[3], 0)

    @unittest.skipUnless(
        os.environ.get("GRIDFORGE_TEST_GL"), "optional offscreen GPU test"
    )
    def test_offscreen_shader(self):
        import numpy as np
        from PIL import Image

        self.sdk()
        points = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0]], dtype="f4")
        vertices = np.hstack((points, np.tile([0, 0, -1, 0, 0], (3, 1)))).astype("f4")
        with patch(
            "gridforge.render._mesh",
            return_value=[("Plate", vertices, np.arange(3, dtype="u4"))],
        ):
            report = render(
                self.a,
                self.output,
                catalog=self.cat,
                sdk=self.base,
                width=300,
                views=[(0, 0), (180, 0)],
            )
        self.assertEqual(len(report["views"]), 2)
        self.assertIn("Plate uses fallback ColorMetalTexture", report["notes"])
        with Image.open(self.output / "view-01.png") as im:
            self.assertNotEqual(im.getpixel((190, 140)), im.getpixel((1, 1)))
            self.assertEqual(im.getpixel((110, 60)), im.getpixel((1, 1)))
        self.assertTrue((self.output / "render.json").exists())

    @unittest.skipUnless(
        os.environ.get("GRIDFORGE_TEST_GL"), "optional offscreen GPU test"
    )
    def test_network_view_preserves_source_indices_and_failed_runs(self):
        import numpy as np

        self.sdk()
        opts = {
            "catalog": self.cat,
            "sdk": self.base,
            "width": 300,
            "finish": "clay",
            "network": True,
        }
        with self.assertRaisesRegex(ValueError, "No recognised"):
            render(self.a, self.output, **opts)
        folder = self.base / "GameData/Vanilla/Content/Blocks"
        for path in folder.glob("Rib_*.def"):
            (folder / path.name.replace("Rib", "CargoContainer")).write_bytes(
                path.read_bytes()
            )
        self.cat.write_text(
            json.dumps(
                {
                    "Rib": self.row,
                    "CargoContainer": dict(
                        self.row, source="Blocks/CargoContainer_Server.def"
                    ),
                }
            )
        )
        layout = self.project(
            "Store", [self.block, dict(self.block, z=3, kind="CargoContainer")]
        )
        points = [[0, 0, 0], [1, 0, 0], [0, 1, 0]]
        vertices = np.hstack((points, np.tile([0, 0, -1, 0, 0], (3, 1)))).astype("f4")
        with patch(
            "gridforge.render._mesh",
            return_value=[("Plate", vertices, np.arange(3, dtype="u4"))],
        ):
            report = render(layout, self.output, views=[(0, 0)], **opts)
        self.assertEqual(report["parts"], 1)
        self.assertEqual(list(report["network"]["rows"].values()), [[1]])
        self.assertFalse(report["network"]["ok"])
        self.assertEqual(report["network"]["issues"][0]["code"], "unserved")

    @unittest.skipUnless(
        os.environ.get("GRIDFORGE_TEST_GL"), "optional offscreen GPU test"
    )
    def test_walkthrough_matches_single_camera_and_reuses_geometry(self):
        import numpy as np

        self.sdk()
        points = [[0, 0, 0], [1, 0, 0], [0, 1, 0]]
        vertices = np.hstack((points, np.tile([0, 0, -1, 0, 0], (3, 1)))).astype("f4")
        cameras = [[1, 1, -7, 1, 1, 1], [1, 1, -7, 1, 1, -12]]
        opts = {"catalog": self.cat, "sdk": self.base, "width": 300, "finish": "clay"}
        with patch(
            "gridforge.render._mesh",
            return_value=[("Plate", vertices, np.arange(3, dtype="u4"))],
        ) as mesh:
            result = render(self.a, self.output, look=cameras, **opts)
            self.assertEqual(mesh.call_count, 1)
            self.assertEqual([v["look"] for v in result["views"]], cameras)
            first = (self.output / "view-01.png").read_bytes()
            self.assertNotEqual(first, (self.output / "view-02.png").read_bytes())
            single = self.base / "one"
            render(self.a, single, look=cameras[0], **opts)
            self.assertEqual(first, (single / "view-01.png").read_bytes())

    @unittest.skipUnless(
        os.environ.get("GRIDFORGE_TEST_GL"), "optional offscreen GPU test"
    )
    def test_mesh_finishes_keep_gaps_and_ignore_materials(self):
        import numpy as np
        from PIL import Image

        self.sdk()

        # Two triangles separated by a slot, plus a decal across it.
        # Both inspection modes treat glass as solid and omit the decal.
        def panel(name, x, width):
            points = [[x, 0, 0], [x + width, 0, 0], [x, 1, 0]]
            vertices = np.hstack((points, np.tile([0, 0, -1, 0, 0], (3, 1)))).astype(
                "f4"
            )
            return (name, vertices, np.arange(3, dtype="u4"))

        geometry = [
            panel("Glass", 0, 0.45),
            panel("Plate", 0.55, 0.45),
            panel("Decal", 0, 1),
        ]
        painted = self.project("Red", [dict(self.block, paint="Red")])

        def sample(path, finish, suffix, sun):
            out = self.base / suffix
            result = render(
                path,
                out,
                catalog=self.cat,
                sdk=self.base,
                width=300,
                views=[(0, 0)],
                finish=finish,
                sun=sun,
            )
            self.assertEqual(result["finish"], finish)
            self.assertIsNone(result["texture_limit"])
            self.assertFalse(result["lighting"]["lamps"])
            self.assertFalse(result["notes"])
            with Image.open(out / "view-01.png") as im:
                self.assertEqual(im.getpixel((150, 150)), im.getpixel((0, 0)))
                self.assertNotEqual(im.getpixel((220, 150)), im.getpixel((0, 0)))
                self.assertEqual(im.getpixel((220, 150)), im.getpixel((115, 150)))
                return im.tobytes()

        with (
            patch("gridforge.render._mesh", return_value=geometry),
            patch(
                "gridforge.render._dds",
                side_effect=AssertionError("unexpected texture read"),
            ),
        ):
            outline = sample(self.a, "silhouette", "one", (0, 0))
            self.assertEqual(outline, sample(painted, "silhouette", "two", (180, 0)))
            clay = sample(self.a, "clay", "three", (0, 0))
            self.assertNotEqual(outline, clay)
            self.assertEqual(clay, sample(painted, "clay", "four", (0, 0)))
            self.assertNotEqual(clay, sample(self.a, "clay", "five", (180, 0)))

    @unittest.skipUnless(
        os.environ.get("GRIDFORGE_TEST_GL"), "optional offscreen GPU test"
    )
    def test_window_layers_and_opaque_depth(self):
        import numpy as np
        from PIL import Image

        self.sdk()

        def triangle(name, z):
            points = np.array([[0, 0, z], [1, 0, z], [0, 1, z]], dtype="f4")
            vertices = np.hstack((points, np.tile([0, 0, -1, 0, 0], (3, 1)))).astype(
                "f4"
            )
            return (name, vertices, np.arange(3, dtype="u4"))

        def sample(label, meshes):
            folder = self.base / label
            with patch("gridforge.render._mesh", return_value=meshes):
                render(
                    self.a,
                    folder,
                    catalog=self.cat,
                    sdk=self.base,
                    width=240,
                    views=[(0, 0)],
                )
            with Image.open(folder / "view-01.png") as im:
                return im.getpixel((148, 112))

        wall = triangle("Plate", 0)
        front = triangle("WindowGlass", -0.25)
        near = triangle("ClearGlass", -0.5)
        back = triangle("WindowGlass", 0.25)
        solid = sample("wall", [wall])
        self.assertEqual(solid, sample("hidden", [back, wall]))
        single = sample("one", [front, wall])
        self.assertNotEqual(single, solid)
        both = sample("two", [front, near, wall])
        self.assertNotEqual(both, single)
        self.assertEqual(both, sample("reordered", [near, front, wall]))

    def test_courier_studies_and_rejected_service_obstruction(self):
        example = runpy.run_path(str(ROOT / "examples/courier.py"))
        sizes = {
            "FighterCockpit300": [6, 8, 12],
            "Battery150": [6, 4, 6],
            "CargoContainer150": [6, 6, 6],
            "IonThruster150": [6, 4, 6],
            "Spotlight50": [2] * 3,
            "Gyroscope50": [2] * 3,
            "ArmorCubeLight50": [2] * 3,
            "ArmorSlopeLight50": [2] * 3,
        }
        faces = ["Up", "Down", "Forward", "Backward", "Right", "Left"]
        rows = {
            k: dict(
                self.row,
                size=v,
                min=[0, 0, 0],
                faces=faces,
                prefab=f"00000000-0000-0000-0000-{i:012}",
            )
            for i, (k, v) in enumerate(sizes.items(), 1)
        }
        self.cat.write_text(json.dumps(rows))
        studies = example["studies"](self.base / "couriers", self.cat)
        self.assertEqual(len(studies["rows"]), 4)
        p, checks = example["courier"]("Swift", self.cat)
        p.put("ArmorCubeLight50", 0, 2, 24)
        self.assertEqual(analyze([p], checks)["issues"][0]["code"], "clearance")
