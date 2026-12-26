"""Optional, local-only SDK mesh renderer. Uses an offscreen OpenGL context."""

import colorsys
import io
import json
import math
import os
import struct
from collections import defaultdict
from hashlib import sha256
from importlib.util import find_spec
from itertools import product
from pathlib import Path

from ._sdk import SDK, xyz
from .catalog import fingerprint
from .export import validate_roots
from .project import parse, read
from .rotation import BY_DIRECTION

DEFAULT_VIEWS = [
    (35, 22),
    (145, 22),
    (0, 0),
    (180, 0),
    (90, 0),
    (-90, 0),
    (0, 90),
    (0, -90),
]
# HSV presets in runtime/Forge.cs.
PAINT = {
    "Coal": (0.59, 0.16, 0.24),
    "Steel": (0.57, 0.09, 0.64),
    "Red": (0.008, 0.78, 0.67),
    "Amber": (0.095, 0.88, 0.94),
    "Oxide": (0.048, 0.84, 0.84),
    "Violet": (0.72, 0.55, 0.80),
    "Chalk": (0.68, 0.055, 0.91),
}


def _dds(path, limit):
    """Select a BC7 mip before decoding so iteration doesn't require full 4K maps."""
    from PIL import Image

    with path.open("rb") as stream:
        header = bytearray(stream.read(148))
        if (
            len(header) != 148
            or header[:4] != b"DDS "
            or header[84:88] != b"DX10"
            or header[128] not in (98, 99)
        ):
            raise ValueError(f"Expected BC7 texture for {path.name}")
        h, w = struct.unpack_from("<II", header, 12)
        levels = struct.unpack_from("<I", header, 28)[0]
        if not (0 < w <= 16384 and 0 < h <= 16384 and levels <= 16):
            raise ValueError(f"Invalid mip chain in {path.name}")
        for _ in range(levels - 1):
            if max(w, h) <= limit:
                break
            stream.seek(((w + 3) // 4) * ((h + 3) // 4) * 16, 1)
            w, h = max(1, w // 2), max(1, h // 2)
        struct.pack_into("<II", header, 12, h, w)
        struct.pack_into("<I", header, 28, 1)
        data = stream.read(((w + 3) // 4) * ((h + 3) // 4) * 16)
    return (
        Image.open(io.BytesIO(header + data))
        .convert("RGBA")
        .transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    )


def _rotation(angles):
    import numpy as np

    result = np.eye(3)
    for i, angle in enumerate(angles):
        j, k = (i + 1) % 3, (i + 2) % 3
        c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        r = np.eye(3)
        r[j, j] = r[k, k] = c
        r[j, k], r[k, j] = -s, s
        result = r @ result
    return result.round(9)


def _mesh(path):
    import assimp_py as f
    import numpy as np

    model = f.import_file(
        str(path),
        f.Process_Triangulate
        | f.Process_PreTransformVertices
        | f.Process_GenSmoothNormals,
    )
    for mesh in model.meshes:
        name = model.materials[mesh.material_index]["NAME"]
        pos = np.asarray(mesh.vertices).reshape(-1, 3)
        normals = np.asarray(mesh.normals).reshape(-1, 3)
        uv = (
            np.asarray(mesh.texcoords[0]).reshape(-1, 2)
            if mesh.texcoords
            else np.zeros((len(pos), 2))
        )
        yield (
            name,
            np.hstack((pos, normals, uv)).astype("f4"),
            np.asarray(mesh.indices).astype("u4"),
        )


def _placements(parts, sdk, mesh_data=None):
    import numpy as np

    if mesh_data is None:
        mesh_data = {}
    grouped = defaultdict(list)
    for plan in parts:
        if plan.progress:
            raise ValueError("SDK renders require completed placements")
        for p in plan.parts:
            grouped[p.kind].append(p)
    for kind, copies in grouped.items():
        entry = parts[0].catalog[kind]
        try:
            models = list(sdk.block(kind, entry))
        except (
            KeyError,
            StopIteration,
            IndexError,
            RuntimeError,
            FileNotFoundError,
        ) as error:
            raise ValueError(
                f"Could not resolve SDK model for {kind!r}: {error}"
            ) from error
        plates = []
        pieces = []
        for path, transform, side, slots in models:
            if path not in mesh_data:
                mesh_data[path] = list(_mesh(path))
                if not mesh_data[path]:
                    raise ValueError(f"No visual mesh for {kind!r}")
            outer = _rotation(side)
            rot = outer @ _rotation(xyz(transform["Rotation"])) * transform["Scale"]
            offset = outer @ xyz(transform["Translation"])
            pieces.append((path, slots, rot, offset))
            if isinstance(slots, str):
                plates.extend(v[:, :3] @ rot.T + offset for _, v, _ in mesh_data[path])
        correction = 0
        if plates:
            # Several composites use off-centre source planes. Align the
            # assembled surface as a whole, before applying placement pose.
            vertices = np.vstack(plates)
            lo, hi = vertices.min(0), vertices.max(0)
            size = np.array(entry["size"])
            if np.max(abs(hi - lo - size * 0.25)) > 0.03:
                sdk.notes.add(f"{kind} plate extents differ from catalogue bounds")
            correction = (np.array(entry["min"]) + (size - 1) / 2) * 0.25 - (
                hi + lo
            ) / 2
        for path, slots, rot, offset in pieces:
            instances = []
            for p in copies:
                axes = BY_DIRECTION[p.forward, p.up]
                pose = np.array([np.eye(3)[abs(d) - 1] * np.sign(d) for d in axes])
                origin = np.array(p.pivot) * 0.25 + pose @ (offset + correction)
                instances.append(
                    [
                        *origin,
                        *colorsys.hsv_to_rgb(*PAINT[p.paint]),
                        *(pose @ rot).T.flat,
                    ]
                )
            yield kind, path, slots, np.array(instances, dtype="f4")


def _camera(points, yaw, pitch, aspect):
    import numpy as np

    y, p = map(math.radians, (yaw, pitch))
    eye = np.array([math.sin(y) * math.cos(p), math.sin(p), -math.cos(y) * math.cos(p)])
    right = np.array([-math.cos(y), 0, -math.sin(y)])
    axes = np.stack((right, np.cross(eye, right), -eye))
    screen = points @ axes.T
    lo, hi = screen.min(0), screen.max(0)
    span = hi - lo
    height = max(span[1], span[0] / aspect, 0.01) * 1.13
    scale = np.array([2 / (height * aspect), 2 / height, 1.8 / max(0.1, span[2])])
    camera = np.eye(4)
    camera[:3, :3] = axes * scale[:, None]
    camera[:3, 3] = -(hi + lo) * 0.5 * scale
    return camera, eye


def _perspective(look, aspect):
    import numpy as np

    eye, target = np.asarray(look, dtype=float).reshape(2, 3) * 0.25
    axis = eye - target
    axis /= np.linalg.norm(axis)
    right = np.cross([0, 1, 0] if abs(axis[1]) < 0.9999 else [0, 0, 1], axis)
    right /= np.linalg.norm(right)
    view = np.eye(4)
    view[:3, :3] = np.stack((right, np.cross(axis, right), axis))
    view[:3, 3] = -view[:3, :3] @ eye
    near, far = 0.03, 10000
    f = 1 / math.tan(math.radians(32))
    projection = np.array(
        [
            [f / aspect, 0, 0, 0],
            [0, f, 0, 0],
            [0, 0, (far + near) / (near - far), 2 * far * near / (near - far)],
            [0, 0, -1, 0],
        ]
    )
    return projection @ view, eye


def _studio(ctx, sdk, plans, angles, width, resolution, look):
    import moderngl as gl
    import numpy as np
    from PIL import Image

    from ._shading import CONTACT, DEPTH, QUAD, SURFACE, VERTEX

    shader = ctx.program(vertex_shader=VERTEX, fragment_shader=SURFACE)
    depth = ctx.program(vertex_shader=VERTEX, fragment_shader=DEPTH)
    maps = {}

    def texture(key, default):
        if key not in maps:
            if isinstance(key, Path):
                image = _dds(key, resolution)
                tex = ctx.texture(image.size, 4, image.tobytes())
                tex.build_mipmaps()
                tex.anisotropy = 4
            else:
                tex = ctx.texture((1, 1), 4, bytes(default))
            maps[key] = tex
        return maps[key]

    meshes = {}
    draws = []
    corners = []
    mesh_data = {}
    for kind, path, slots, instances in _placements(plans, sdk, mesh_data):
        if path not in meshes:
            meshes[path] = [
                (
                    name,
                    ctx.buffer(v),
                    ctx.buffer(i),
                    np.array(list(product(*zip(v[:, :3].min(0), v[:, :3].max(0))))),
                )
                for name, v, i in mesh_data.pop(path)
            ]
        inst = ctx.buffer(instances)
        for name, vertices, indices, box in meshes[path]:
            key = slots if isinstance(slots, str) else slots.get(name)
            material = sdk.materials.get(key, {})
            textures = []
            for channel, default in (
                ("ColorMetalTexture", (135, 135, 135, 80)),
                ("NormalRoughnessTexture", (128, 128, 255, 140)),
                ("ExtensionsTexture", (255, 0, 0, 255)),
            ):
                guid = material.get(channel) or ""
                file = sdk.textures.get(guid.removeprefix("{G}"))
                if not file or not file.is_file():
                    sdk.notes.add(f"{name} uses fallback {channel}")
                    file = None
                textures.append(texture(file or channel, default))
            shaded = ctx.vertex_array(
                shader,
                [
                    (vertices, "3f 3f 2f", "vertex", "normal", "uv"),
                    (inst, "3f 3f 9f /i", "origin", "paint", "rotation"),
                ],
                indices,
            )
            shadow = ctx.vertex_array(
                depth,
                [
                    (vertices, "3f 20x", "vertex"),
                    (inst, "3f 12x 9f /i", "origin", "rotation"),
                ],
                indices,
            )
            glass = "glass" in name.lower() or "transparent" in name.lower()
            decal = "decal" in name.lower()
            draws.append(
                (
                    glass,
                    decal,
                    shaded,
                    shadow,
                    textures,
                    len(instances),
                    isinstance(slots, str),
                )
            )
            corners.append(
                (
                    box @ instances[:, 6:].reshape(-1, 3, 3) + instances[:, None, :3]
                ).reshape(-1, 3)
            )
    if not corners:
        raise ValueError("No SDK mesh triangles found")
    points = np.vstack(corners)
    draws.sort(key=lambda d: d[:2])
    light, direction = _camera(points, -32, 45, 1)
    target = ctx.depth_texture((2048, 2048))
    target.repeat_x = target.repeat_y = False
    shadows = ctx.framebuffer(depth_attachment=target)
    shadows.use()
    ctx.enable(gl.DEPTH_TEST)
    ctx.clear(depth=1)
    depth["camera"].write(light.T.astype("f4").tobytes())
    for glass, decal, _, vao, _, count, _ in draws:
        if not glass and not decal:
            vao.render(instances=count)
    shader["lightCamera"].write(light.T.astype("f4").tobytes())
    shader["light"].value = tuple(direction)
    for n, key in enumerate(("cm", "nr", "extra", "shadows")):
        shader[key].value = n
    target.use(3)
    size = (width, width * 2 // 3)
    frame = ctx.simple_framebuffer(size, samples=4)
    z = ctx.depth_texture(size)
    z.compare_func = ""
    z.repeat_x = z.repeat_y = False
    picture = ctx.texture(size, 4)
    resolved = ctx.framebuffer([picture], z)
    contact = ctx.program(vertex_shader=QUAD, fragment_shader=CONTACT)
    contact["depth"].value = 0
    contact["picture"].value = 1
    quad = ctx.vertex_array(contact, [])
    result = ctx.simple_framebuffer(size)
    ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
    ctx.depth_func = "<="
    shader["perspective"].value = look is not None
    for yaw, pitch in angles:
        aspect = size[0] / size[1]
        matrix, eye = (
            _perspective(look, aspect)
            if look is not None
            else _camera(points, yaw, pitch, aspect)
        )
        shader["camera"].write(matrix.T.astype("f4").tobytes())
        shader["eye"].value = tuple(eye)
        frame.use()
        frame.clear(0.058, 0.078, 0.11)
        ctx.disable(gl.BLEND)
        ctx.enable(gl.DEPTH_TEST)
        for glass, decal, vao, _, textures, count, plate in draws:
            if glass:
                ctx.enable(gl.BLEND)
            shader["glass"].value = glass
            shader["plate"].value = plate
            shader["decal"].value = decal
            for i, tex in enumerate(textures):
                tex.use(i)
            vao.render(instances=count)
        ctx.copy_framebuffer(resolved, frame)
        result.use()
        ctx.disable(gl.DEPTH_TEST | gl.BLEND)
        z.use(0)
        picture.use(1)
        contact["inverseCamera"].write(np.linalg.inv(matrix).T.astype("f4").tobytes())
        quad.render(vertices=3)
        yield Image.frombytes("RGB", size, result.read(alignment=1)).transpose(
            Image.Transpose.FLIP_TOP_BOTTOM
        )


def render(
    path,
    output,
    *,
    catalog=None,
    sdk=None,
    root=None,
    views=None,
    width=960,
    resolution=1024,
    look=None,
):
    location = sdk or os.environ.get("GRIDFORGE_SDK")
    if not location:
        raise ValueError("Supply --sdk or GRIDFORGE_SDK with the Mod SDK folder")
    source = SDK(location)
    source_hash = sha256(Path(path).read_bytes()).hexdigest()
    name, plans, _ = parse(read(path), catalog)
    validate_roots(plans)
    if root is not None:
        plans = [p for p in plans if p.name == root]
        if not plans:
            raise ValueError(f"Unknown root {root!r}")
    angles = DEFAULT_VIEWS if views is None else views
    if look is not None:
        if (
            views
            or len(look) != 6
            or any(not math.isfinite(x) or abs(x) > 2**31 for x in look)
            or math.dist(look[:3], look[3:]) < 0.001
        ):
            raise ValueError(
                "Supply distinct finite eye and target cell positions without --view"
            )
        angles = [(0, 0)]
    if not 1 <= len(angles) <= 32 or any(
        not math.isfinite(y) or not -90 <= p <= 90 for y, p in angles
    ):
        raise ValueError("Use 1 to 32 finite views with elevation in [-90,90]")
    if not 240 <= width <= 3840 or resolution not in (256, 512, 1024, 2048):
        raise ValueError(
            "Use width 240 to 3840 and texture size 256, 512, 1024 or 2048"
        )
    try:
        if not find_spec("assimp_py") or not find_spec("numpy"):
            raise ImportError
        import moderngl
        from PIL import Image, ImageDraw
    except ImportError as error:
        raise ValueError(
            "Install the optional render extra with python -m pip install -e '.[render]'"
        ) from error
    folder = Path(output)
    folder.mkdir(parents=True, exist_ok=False)
    cols = math.ceil(math.sqrt(len(angles))) if len(angles) != 8 else 2
    w = min(540, width)
    h = w * 2 // 3
    board = Image.new(
        "RGB", (w * cols, (h + 24) * math.ceil(len(angles) / cols)), "#111a24"
    )
    draw = ImageDraw.Draw(board)
    files = []
    try:
        ctx = moderngl.create_standalone_context()
    except Exception as error:
        raise ValueError(
            f"Cannot create an offscreen OpenGL 3.3 context: {error}"
        ) from error
    try:
        for i, image in enumerate(
            _studio(ctx, source, plans, angles, width, resolution, look)
        ):
            file = f"view-{i + 1:02}.png"
            image.save(folder / file, compress_level=2)
            x, y = i % cols * w, i // cols * (h + 24)
            board.paste(image.resize((w, h), Image.Resampling.LANCZOS), (x, y + 24))
            yaw, pitch = angles[i]
            label = (
                "PERSPECTIVE"
                if look
                else f"{i + 1:02}    YAW {yaw:g}    ELEV {pitch:g}"
            )
            draw.text((x + 10, y + 5), label, fill="#70efce")
            files.append(
                {"file": file, "look": look}
                if look
                else {"file": file, "yaw": yaw, "elevation": pitch}
            )
    except (
        moderngl.Error,
        RuntimeError,
        IndexError,
        TypeError,
        AttributeError,
    ) as error:
        raise ValueError(f"SDK render failed: {error}") from error
    finally:
        ctx.release()
    board.save(folder / "sheet.png")
    report = {
        "name": name,
        "root": root,
        "views": files,
        "parts": sum(len(p.parts) for p in plans),
        "catalog": fingerprint(plans[0].catalog),
        "build": plans[0].catalog.build,
        "source_sha256": source_hash,
        "width": width,
        "texture_limit": resolution,
        "notes": sorted(source.notes),
        "mode": "SDK meshes, approximate studio materials and lighting",
    }
    (folder / "render.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    return dict(report, sheet=str(folder / "sheet.png"))
