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

        from gridforge._viewport import Models

        events = Mock(spec=glfw)
        keys = [glfw.KEY_RIGHT, glfw.KEY_LEFT, glfw.KEY_R, glfw.KEY_R, glfw.KEY_ESCAPE]
        events.window_should_close.side_effect = [False] * len(keys) + [True]
        events.get_framebuffer_size.return_value = (980, 600)
        events.get_window_content_scale.return_value = (1, 1)
        events.PRESS = glfw.PRESS
        for key in ("RIGHT", "LEFT", "R", "ESCAPE"):
            setattr(events, "KEY_" + key, getattr(glfw, "KEY_" + key))
        port = Mock(
            size=(980, 600),
            index=0,
            models=Models([Path("one.json"), Path("two.json")]),
        )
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
            viewer._run(events, None, port, args, ready, Mock())
        self.assertEqual([scene for scene, _ in shown], [a, b, a, a, edited])
        self.assertIn("broken", shown[3][1])
        self.assertEqual(shown[4][1], "")
        self.assertEqual(load.call_count, 4)
        self.assertEqual(port.camera.fit.call_count, 3)
        ready.assert_called_once()
        self.assertEqual(ready.call_args.args[0]["models"], 2)

    @unittest.skipUnless(RENDER, "optional render extra")
    def test_sidebar_clips_scrolls_and_follows_selection(self):
        from gridforge._viewport import Models

        menu = Models([Path(str(n)) / "blueprint.json" for n in range(50)])
        menu.layout(1, 420)
        self.assertIsNone(menu.hit(20, 20))
        menu.open = True
        menu.layout(1, 420)
        self.assertEqual(menu.hit(20, 20), 0)
        self.assertIsNone(menu.hit(20, menu.pitch + 1))
        self.assertIsNone(menu.hit(menu.width - 1, 30))
        menu.scroll(2 * menu.pitch)
        self.assertEqual(menu.hit(20, 20), 2)
        self.assertNotIn(1, menu.visible())
        menu.reveal(49)
        self.assertEqual(menu.offset, menu.limit)
        self.assertEqual(sum(menu.thumb()), menu.height)
        self.assertEqual(menu.hit(20, 400), 49)
        menu.reveal(0)
        self.assertEqual(menu.offset, 0)
        menu.failed.add(1)
        menu.previews[2] = None
        self.assertEqual(menu.image(0).size, (menu.width, menu.height))

    @unittest.skipUnless(RENDER and find_spec("glfw"), "optional render extra")
    def test_browse_directly_and_recover_from_a_missing_preview(self):
        from concurrent.futures import Future

        import glfw
        from PIL import Image

        from gridforge._viewport import Models

        models = Models([Path(f"file{n}.json") for n in range(8)])
        models.layout(1, 514)
        port = Mock(
            size=(980, 600), area=(700, 514), models=models, index=0, bar=54, foot=32
        )
        port.hit.return_value = None

        def toggle(action):
            self.assertEqual(action, "models")
            models.open = not models.open
            models.layout(1, 514)

        port.action.side_effect = toggle
        events = Mock(spec=glfw)
        events.PRESS = glfw.PRESS
        events.KEY_M = glfw.KEY_M
        events.KEY_ESCAPE = glfw.KEY_ESCAPE
        events.get_framebuffer_size.return_value = (
            events.get_window_size.return_value
        ) = port.size
        events.get_window_content_scale.return_value = (1, 1)
        events.get_cursor_pos.return_value = (764, 54 + 2 * models.pitch + 18)
        events.window_should_close.side_effect = [False] * 5 + [True]

        def press(code):
            events.set_key_callback.call_args.args[1](None, code, 0, glfw.PRESS, 0)

        def select():
            events.set_mouse_button_callback.call_args.args[1](None, 0, glfw.PRESS, 0)

        def scroll():
            events.set_scroll_callback.call_args.args[1](None, 0, -3)

        actions = iter(
            [
                lambda: press(glfw.KEY_M),
                scroll,
                select,
                lambda: press(glfw.KEY_ESCAPE),
                lambda: press(glfw.KEY_ESCAPE),
            ]
        )

        def dispatch(*_):
            next(actions)()

        events.wait_events.side_effect = events.wait_events_timeout.side_effect = (
            dispatch
        )
        worker = Mock()
        failed = Future()
        failed.set_exception(ValueError("unavailable"))
        image = Image.new("RGB", (32, 17))
        ok = Future()
        ok.set_result(image)
        worker.submit.side_effect = [failed, ok, ok]
        with (
            patch.object(
                viewer, "_load", return_value=(Mock(), {"name": "demo", "parts": 2})
            ) as load,
            patch.object(viewer, "_thumbnail", return_value=image),
        ):
            viewer._run(events, None, port, Mock(), None, worker)
        self.assertEqual(
            [call.args[-1] for call in load.call_args_list],
            [models.paths[0], models.paths[3]],
        )
        self.assertIsNone(models.previews[1])
        self.assertIs(models.previews[3], image)
        self.assertEqual(port.index, 3)
        port.camera.zoom.assert_not_called()
        self.assertFalse(models.open)
        events.set_window_should_close.assert_called_once_with(None, True)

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
        view = Viewport(ctx, "studio", [Path("one.json"), Path("two.json")])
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
            view.models.previews[0] = viewer._thumbnail(ctx, view.scene)
            self.assertEqual(view.models.previews[0].size, (320, 170))
            height = view.camera.height
            self.assertNotEqual(view.hit(45, 28), "models")
            view.action(view.hit(945, 28))
            self.assertTrue(view.models.open)
            self.assertAlmostEqual(
                view.aspect, (990 - view.models.width) / view.area[1]
            )
            docked = ctx.simple_framebuffer(view.size)
            view.draw(docked)
            self.assertEqual(ctx.error, "GL_NO_ERROR")
            # Sample the mint outline at the left edge of the right-hand card.
            x = view.area[0] + view.models.gap
            y = view.size[1] - view.bar - 50
            self.assertEqual(
                docked.read(viewport=(x, y, 1, 1)), bytes.fromhex("70efce")
            )
            view.action("models")
            self.assertAlmostEqual(view.camera.height, height)
            load.assert_called_once()
