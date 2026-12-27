"""Interactive viewing without a desktop, network or game files."""

import json
import os
import sys
import unittest
from importlib.util import find_spec
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

from gridforge import cli, viewer

RENDER = all(find_spec(name) for name in ("numpy", "moderngl", "PIL"))


class Viewer(unittest.TestCase):
    def test_view_command_no_output_required(self):
        argv = ["gridforge", "view", "a.json", "b.json", "--finish", "clay", "--detach"]
        with (
            patch.object(sys, "argv", argv),
            patch.object(viewer, "view", return_value={}) as launch,
            patch("builtins.print"),
        ):
            self.assertEqual(cli.main(), 0)
        (args,) = launch.call_args.args
        self.assertEqual((args.file, args.more), (Path("a.json"), [Path("b.json")]))
        self.assertEqual((args.finish, args.texture, args.detach), ("clay", 512, True))
        self.assertFalse(hasattr(args, "output"))

    def test_native_folder_requires_game_and_discards_staging(self):
        with TemporaryDirectory() as folder, patch.dict(os.environ, {}, clear=True):
            path = Path(folder)
            args = SimpleNamespace(game=None, catalog=None)
            with self.assertRaisesRegex(ValueError, "--game"):
                viewer._document(args, path)
            args.game = "fixture"

            def load(source, target):
                self.assertEqual(source, path)
                self.assertFalse(target.is_relative_to(path))
                target.mkdir()
                (target / "blueprint.json").write_text('{"grids":[]}')

            with patch("gridforge.blueprint.Bridge") as bridge:
                bridge.return_value.load.side_effect = load
                data, catalog = viewer._document(args, path)
                self.assertEqual(data, {"grids": []})
                self.assertIs(catalog, bridge.return_value.catalog)
                self.assertFalse(bridge.call_args.args[2].exists())
            self.assertEqual(list(path.iterdir()), [])

    def test_auto_profile_per_model(self):
        args = SimpleNamespace(catalog=None)
        with (
            TemporaryDirectory() as folder,
            patch("gridforge._profile.cached_for", return_value="profile") as cached,
        ):
            path = Path(folder) / "design.json"
            for data, expected in (
                ({"mods": {"kit": "123"}}, "profile"),
                ({"name": "stock"}, None),
            ):
                path.write_text(json.dumps(data))
                self.assertEqual(viewer._document(args, path), (data, expected))
            cached.assert_called_once()

    @unittest.skipUnless(RENDER and find_spec("glfw"), "optional render extra")
    def test_window_events_reload_and_reject_bad_revision(self):
        import glfw

        events = Mock(spec=glfw)
        keys = [glfw.KEY_RIGHT, glfw.KEY_LEFT, glfw.KEY_R, glfw.KEY_R, glfw.KEY_ESCAPE]
        events.window_should_close.side_effect = [False] * len(keys) + [True]
        events.get_framebuffer_size.return_value = (980, 600)
        events.get_window_content_scale.return_value = (1, 1)
        events.PRESS = glfw.PRESS
        for key in ("RIGHT", "LEFT", "R", "ESCAPE"):
            setattr(events, "KEY_" + key, getattr(glfw, "KEY_" + key))
        port = Mock(size=(980, 600), index=0)
        shown = []

        def dispatch():
            shown.append((port.scene, port.status))
            callback = events.set_key_callback.call_args.args[1]
            callback(None, keys.pop(0), 0, glfw.PRESS, 0)

        events.wait_events.side_effect = dispatch
        args = SimpleNamespace(file="one.json", more=["two.json"])
        ready = Mock()
        report = {"name": "demo", "parts": 2}
        a, b, edited = Mock(), Mock(), Mock()
        with patch.object(
            viewer,
            "_load",
            side_effect=[
                (a, report),
                (b, report),
                ValueError("broken"),
                (edited, report),
            ],
        ) as load:
            viewer._run(events, None, port, args, ready)
        self.assertEqual([scene for scene, _ in shown], [a, b, a, a, edited])
        self.assertIn("broken", shown[3][1])
        self.assertEqual(shown[4][1], "")
        self.assertEqual(load.call_count, 4)
        self.assertEqual(port.camera.fit.call_count, 3)
        ready.assert_called_once()
        self.assertEqual(ready.call_args.args[0]["models"], 2)

    @unittest.skipUnless(RENDER, "optional render extra")
    def test_fit_pan_zoom_and_orbit(self):
        import numpy as np

        from gridforge._viewport import Camera

        points = np.array(list(product([-1, 21], [9, 15], [2, 7])))
        camera = Camera()
        for perspective in (False, True):
            camera.perspective = perspective
            camera.yaw = camera.pitch = 0
            camera.fit(points, 2)

            def project(point):
                matrix, _ = camera.matrix(2)
                clip = matrix @ [*point, 1]
                self.assertGreater(clip[3], 0)
                return clip[:3] / clip[3]

            for corner in points:
                self.assertTrue((abs(project(corner)) < 1).all())
            np.testing.assert_allclose(camera.target, [10, 12, 4.5])
            centre = camera.target.copy()
            camera.pan(40, 20, 200)
            np.testing.assert_allclose(project(centre)[:2], [0.2, -0.2])
            height = camera.height
            camera.zoom(3, 40, 20, 200)
            self.assertLess(camera.height, height)
            np.testing.assert_allclose(project(centre)[:2], [0.2, -0.2])
            camera.orbit(55, 500)
            self.assertEqual(camera.pitch, 90)
            self.assertTrue(np.isfinite(project(centre)).all())

    @unittest.skipUnless(
        os.environ.get("GRIDFORGE_TEST_GL"), "optional offscreen GPU test"
    )
    def test_reuse_finish_focus_and_resize(self):
        import moderngl
        import numpy as np

        from gridforge._viewport import Viewport, focus
        from gridforge.render import _upload

        points = [[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]]
        vertices = np.hstack((points, np.tile([0, 0, -1, 0, 0], (4, 1)))).astype("f4")
        indices = np.array([0, 1, 2, 2, 3, 0], dtype="u4")
        sdk = SimpleNamespace(
            geometry_only=False, materials={}, textures={}, notes=set(), emitters={}
        )

        def placements(plans, sdk, meshes, selected, check):
            meshes["mesh"] = [("Glass", vertices, indices)]
            yield (
                "Test",
                "mesh",
                {},
                np.array([[0, 0, 0, 1, 1, 1, *np.eye(3).flat]], dtype="f4"),
            )

        ctx = moderngl.create_standalone_context()
        self.addCleanup(ctx.release)
        view = Viewport(ctx, "studio", 2)
        view.resize(800, 500, 1)
        with patch("gridforge.render._placements", side_effect=placements) as load:
            view.scene = _upload(ctx, sdk, [], 256, (35, 45), False)
            view.action("Front")
            screen = ctx.simple_framebuffer(view.size)

            def sample(mode):
                (box,) = [box for box, key in view.buttons if key == mode]
                view.action(view.hit(box[0] + 1, box[1] + 1))
                view.draw(screen)
                self.assertEqual(ctx.error, "GL_NO_ERROR")
                return screen.read(viewport=(400, 250, 1, 1))

            studio = sample("studio")

            def centre():
                return focus(view.frame.resolved, view.matrix, 400, view.area[1] // 2)

            self.assertIsNone(centre())
            clay = sample("clay")
            np.testing.assert_allclose(centre(), [0, 0, 0], atol=0.01)
            self.assertNotEqual(studio, clay)
            self.assertNotIn(sample("silhouette"), [studio, clay])
            self.assertEqual(studio, sample("studio"))
            view.resize(990, 550, 1)
            view.action("projection")
            view.action("fit")
            view.draw(ctx.simple_framebuffer(view.size))
            self.assertEqual(ctx.error, "GL_NO_ERROR")
            load.assert_called_once()
