"""Local interactive SDK inspection. Keep the optional display stack lazy."""

import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

from ._library import collect


def _detached(args):
    # Managed wrappers can supply a private package and a separate dependency
    # directory. Pass their import path and options as data, outside the shell.
    bootstrap = (
        "import json, sys; sys.path[:] = json.loads(sys.stdin.readline()); "
        "from gridforge.viewer import _child; _child()"
    )
    process = subprocess.Popen(
        [sys.executable, "-I", "-B", "-c", bootstrap],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        start_new_session=os.name != "nt",
        text=True,
    )
    with process.stdin as stream:
        print(json.dumps(sys.path), file=stream)
        print(json.dumps(vars(args), default=str), file=stream)
    with process.stdout as stream:
        line = stream.readline()
    if not line:
        raise ValueError(
            "Viewer exited before drawing. Retry without --detach for diagnostics."
        )
    result = json.loads(line)
    if "error" in result:
        raise ValueError(result["error"])
    return result


def _child():
    def notify(result):
        print(json.dumps(result), flush=True)
        sys.stdout.close()

    try:
        args = SimpleNamespace(**json.loads(sys.stdin.readline()))
        if args.link:
            from ._viewer_link import serve

            # Fail before returning a link if the folder or installation is absent.
            paths, _ = collect([args.file, *args.more])
            if not any(path.exists() for path in paths):
                raise ValueError("No matching designs found")
            if not (args.sdk or os.environ.get("GRIDFORGE_SDK")):
                raise ValueError(
                    "Supply --sdk or GRIDFORGE_SDK with the Mod SDK folder"
                )
            if all(path.is_dir() for path in paths) and not (
                args.game or os.environ.get("GRIDFORGE_GAME")
            ):
                raise ValueError(
                    "Supply --game or GRIDFORGE_GAME for native blueprint folders"
                )
            args.link = False
            serve(lambda: _detached(args), notify)
        else:
            _open(args, notify)
    except Exception as error:
        if not sys.stdout.closed:
            notify({"error": str(error)})
        raise


def view(args):
    if args.detach or args.link:
        return _detached(args)
    return _open(args)


def _open(args, ready=None):
    try:
        import assimp_py  # noqa: F401
        import glfw
        import moderngl

        from ._viewport import Viewport
    except ImportError as error:
        raise ValueError(
            "Install the render extra with python -m pip install -e '.[render]'"
        ) from error

    paths, folders = collect([args.file, *args.more])
    if not glfw.init():
        raise ValueError(
            "Cannot initialize GLFW. Use a graphical session with OpenGL 3.3."
        )
    ctx = None
    try:
        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
        glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
        glfw.window_hint(glfw.VISIBLE, False)
        window = glfw.create_window(1280, 800, "GridForge", None, None)
        if not window:
            raise ValueError("Cannot create the OpenGL 3.3 viewer window")
        glfw.set_window_size_limits(window, 800, 420, glfw.DONT_CARE, glfw.DONT_CARE)
        glfw.make_context_current(window)
        glfw.swap_interval(1)
        ctx = moderngl.create_context()
        ctx.gc_mode = "auto"
        port = Viewport(ctx, args.finish, paths)
        port.models.folders = folders
        port.models.open = bool(folders)
        with ThreadPoolExecutor(max_workers=1) as worker:
            return _run(glfw, window, port, args, ready, worker)
    except (
        moderngl.Error,
        RuntimeError,
        IndexError,
        TypeError,
        AttributeError,
    ) as error:
        raise ValueError(f"SDK viewer failed: {error}") from error
    finally:
        if ctx is not None:
            ctx.release()
        glfw.terminate()


def _document(args, path):
    from ._profile import MANIFEST, cached_for
    from .project import read

    catalog = args.catalog
    if path.is_dir():
        from .blueprint import Bridge

        game = args.game or os.environ.get("GRIDFORGE_GAME")
        if not game:
            raise ValueError(
                "Supply --game or GRIDFORGE_GAME for a native blueprint folder"
            )
        if catalog is None and (path / MANIFEST).is_file():
            catalog = cached_for(read(path / MANIFEST))
        with tempfile.TemporaryDirectory() as folder:
            temp = Path(folder)
            bridge = Bridge(game, catalog, temp)
            bridge.load(path, temp / "import")
            return read(temp / "import/blueprint.json"), bridge.catalog

    data = read(path)
    if (
        catalog is None
        and isinstance(data, dict)
        and ("mods" in data or data.get("mod_profile"))
    ):
        catalog = cached_for(data)
    return data, catalog


def _load(ctx, args, path):
    from .render import _inputs, _upload

    data, catalog = _document(args, path)
    source, name, plans, native, selected, _ = _inputs(
        data,
        catalog,
        args.sdk,
        args.root,
        args.align,
        args.network,
        args.steer,
        args.compression,
        args.door_open,
        args.sun,
        False,
    )
    scene = _upload(
        ctx,
        source,
        plans,
        args.texture,
        args.sun,
        not native and not args.lamps_off,
        selected,
    )
    count = (
        sum(map(len, selected.values()))
        if selected
        else sum(len(p.parts) for p in plans)
    )
    return scene, {"name": name, "parts": count, "roots": len(plans)}


def _thumbnail(ctx, scene):
    from PIL import Image

    from .render import _camera, _Frame

    size = 320, 170
    matrix, eye = _camera(scene.points, 35, 22, size[0] / size[1])
    frame = _Frame(ctx, size)
    result = frame.draw(scene, matrix, eye, False, "studio")
    return Image.frombytes("RGB", size, result.read(alignment=1)).transpose(
        Image.Transpose.FLIP_TOP_BOTTOM
    )


def _preview(args, path):
    """The worker owns its GL context. Only an RGB image crosses threads."""
    import moderngl
    from PIL import Image, ImageOps

    if path.is_dir():
        # Browsing a folder must not invoke the native importer for each icon.
        if not (path / "icon.png").is_file():
            return None
        with Image.open(path / "icon.png") as icon:
            return ImageOps.pad(icon.convert("RGB"), (320, 170), color="#0f141c")
    ctx = moderngl.create_standalone_context()
    try:
        options = SimpleNamespace(**{**vars(args), "texture": 256})
        scene, _ = _load(ctx, options, path)
        return _thumbnail(ctx, scene)
    finally:
        ctx.release()


def _run(glfw, window, port, args, ready, worker):
    import moderngl

    from ._viewport import FINISHES, focus

    models = port.models
    paths = models.paths
    preview = None
    preview_index = None
    keys = {
        glfw.KEY_1: FINISHES[0],
        glfw.KEY_2: FINISHES[1],
        glfw.KEY_3: FINISHES[2],
        glfw.KEY_M: "models",
        glfw.KEY_F: "fit",
        glfw.KEY_HOME: "Iso",
        glfw.KEY_P: "projection",
        glfw.KEY_R: "reload",
        glfw.KEY_LEFT: "previous",
        glfw.KEY_RIGHT: "next",
    }
    pending = 0
    position = 0
    previous = None
    drag = click = scrollbar = None
    dirty = True
    shown = False
    report = None

    def cursor():
        x, y = glfw.get_cursor_pos(window)
        w, h = glfw.get_window_size(window)
        return x * port.size[0] / max(1, w), y * port.size[1] / max(1, h)

    def add(items):
        known = set(paths)
        paths.extend(path for path in items if path not in known)
        port.resize(*port.size, glfw.get_window_content_scale(window)[0])

    def act(action):
        nonlocal pending, dirty
        if isinstance(action, int):
            if action != port.index:
                pending = action
        elif action == "reload":
            if models.folders:
                try:
                    items, _ = collect(models.folders)
                except ValueError:
                    # Still reload the active file if the source tree is now empty.
                    pass
                else:
                    add(items)
            pending = port.index
        elif action in ("previous", "next"):
            if len(paths) == 1:
                return
            pending = (position + (1 if action == "next" else -1)) % len(paths)
        else:
            port.action(action)
        dirty = True

    def key(_, code, scan, state, mods):
        if state == glfw.PRESS:
            if code == glfw.KEY_ESCAPE:
                if models.open:
                    act("models")
                else:
                    glfw.set_window_should_close(window, True)
            elif code in keys:
                act(keys[code])

    def mouse(_, button, state, mods):
        nonlocal drag, click, scrollbar, dirty
        drag = scrollbar = None
        if state != glfw.PRESS:
            return
        x, y = cursor()
        if action := port.hit(x, y):
            act(action)
            return
        if not port.bar <= y < port.size[1] - port.foot:
            return
        if models.open and x >= port.area[0]:
            x -= port.area[0]
            if x >= models.width - models.gap and models.limit:
                top, height = models.thumb()
                scrollbar = y - port.bar - top
                if not 0 <= scrollbar <= height:
                    scrollbar = height / 2
                    move()
                return
            index = models.hit(x, y - port.bar)
            if index is not None:
                act(index)
            click = None
            return
        pan = button != glfw.MOUSE_BUTTON_LEFT or mods & glfw.MOD_SHIFT
        now = glfw.get_time()
        if (
            not pan
            and click
            and now - click[0] < 0.35
            and abs(x - click[1]) + abs(y - click[2]) < 6
        ):
            point = focus(port.frame.resolved, port.matrix, x, y - port.bar)
            if point is not None:
                port.camera.target = point
                dirty = True
            click = None
        else:
            click = None if pan else (now, x, y)
            drag = pan, x, y

    def move(*_):
        nonlocal drag, dirty
        x, y = cursor()
        if scrollbar is not None and models.open:
            _, height = models.thumb()
            offset = (
                (y - port.bar - scrollbar)
                * models.limit
                / max(1, models.height - height)
            )
            models.scroll(offset - models.offset)
            dirty = True
        elif drag:
            pan, last_x, last_y = drag
            if pan:
                port.camera.pan(x - last_x, y - last_y, port.area[1])
            else:
                port.camera.orbit((x - last_x) / port.scale, (y - last_y) / port.scale)
            drag = pan, x, y
            dirty = True

        elif models.open:
            hover = models.hit(x - port.area[0], y - port.bar)
            if hover != models.hover:
                models.hover = hover
                models.texture = None
                dirty = True

    def scroll(_, horizontal, steps):
        nonlocal dirty
        x, y = cursor()
        width, height = port.area
        if port.bar <= y < height + port.bar:
            if models.open and x >= width:
                models.scroll(-steps * models.pitch / 3)
            else:
                port.camera.zoom(
                    steps,
                    x - width / 2,
                    y - port.bar - height / 2,
                    height,
                )
            dirty = True

    def drop(_, files):
        nonlocal pending, dirty
        if not files:
            return
        try:
            items, folders = collect(files)
        except (ValueError, OSError) as exc:
            port.status = str(exc)
            port.update_controls()
        else:
            models.folders.extend(
                folder for folder in folders if folder not in models.folders
            )
            models.open = models.open or bool(folders)
            pending = len(paths)
            add(items)
            if pending == len(paths):
                pending = paths.index(items[0])
        dirty = True

    def refresh(*_):
        nonlocal dirty
        dirty = True

    glfw.set_drop_callback(window, drop)
    glfw.set_key_callback(window, key)
    glfw.set_mouse_button_callback(window, mouse)
    glfw.set_cursor_pos_callback(window, move)
    glfw.set_scroll_callback(window, scroll)
    glfw.set_window_refresh_callback(window, refresh)
    glfw.set_framebuffer_size_callback(window, refresh)

    while not glfw.window_should_close(window):
        width, height = glfw.get_framebuffer_size(window)
        if preview is not None and preview.done():
            # A user selection or reload may already have supplied a newer image.
            if (
                preview_index not in models.previews
                and preview_index not in models.failed
            ):
                models.previews[preview_index] = (
                    None if preview.exception() else preview.result()
                )
                models.texture = None
                dirty = models.open or dirty
            preview = None
        if dirty and width > 0 and height > 0:
            if report is None or port.size != (width, height):
                port.resize(width, height, glfw.get_window_content_scale(window)[0])
            if pending is not None:
                position = pending
                path = paths[pending]
                glfw.set_window_title(window, f"GridForge  |  Loading {path.name} ...")
                try:
                    # Keep just the last alternative for quick A/B comparisons.
                    # Release it before staging a new upload or a forced reload.
                    if previous is not None and previous[0] == pending:
                        _, scene, new_report = previous
                    else:
                        previous = None
                        if models.open and report is not None:
                            models.loading = pending
                            models.reveal(pending)
                            port.draw(port.ctx.screen)
                            glfw.swap_buffers(window)
                        scene, new_report = _load(port.ctx, args, path)
                except (
                    moderngl.Error,
                    ValueError,
                    KeyError,
                    OSError,
                    RuntimeError,
                    TypeError,
                    IndexError,
                    AttributeError,
                ) as error:
                    models.failed.add(pending)
                    if report is None:
                        if models.folders and pending + 1 < len(paths):
                            pending += 1
                            continue
                        raise
                    models.texture = None
                    port.status = f"Still showing {paths[port.index].name}. Could not load {path.name}  |  {error}"
                else:
                    if report is not None and pending != port.index:
                        previous = port.index, port.scene, report
                    port.scene = scene
                    port.status = ""
                    if report is None or pending != port.index:
                        port.camera.fit(scene.points, port.aspect)
                    models.failed.discard(pending)
                    models.titles.pop(pending, None)
                    if pending == port.index or not models.previews.get(pending):
                        models.previews.pop(pending, None)
                    models.reveal(pending)
                    report = new_report
                    port.index = pending
                    title = f"GridForge  |  {path.name}  /  {report['name']}  /  {report['parts']:,} blocks"
                models.loading = None
                port.update_controls()
                pending = None
                glfw.set_window_title(window, title)
            if models.open:
                if port.index not in models.previews:
                    models.previews[port.index] = _thumbnail(port.ctx, port.scene)
                    models.texture = None
                if preview is None:
                    for index in models.visible():
                        if index not in models.previews and index not in models.failed:
                            preview_index = index
                            preview = worker.submit(_preview, args, paths[index])
                            break
            port.draw(port.ctx.screen)
            glfw.swap_buffers(window)
            dirty = False
            if not shown:
                shown = True
                glfw.show_window(window)
                glfw.post_empty_event()
                dirty = True
                if ready:
                    ready(dict(report, pid=os.getpid(), models=len(paths)))
        if preview is not None:
            glfw.wait_events_timeout(0.06)
        else:
            glfw.wait_events()
    return dict(report, models=len(paths), closed=True)
