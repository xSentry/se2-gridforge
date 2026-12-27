"""Optional, local-only SDK mesh renderer. Shared OpenGL pipeline for PNGs and the viewport."""

import colorsys
import io
import json
import math
import os
import struct
from collections import defaultdict
from dataclasses import dataclass
from hashlib import sha256
from importlib.util import find_spec
from itertools import product
from pathlib import Path

from ._glazing import Glazing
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


def _wheel_contacts(parts, copies, meshes, rotation, offset):
    """One sample per wheel / occupied block pair. Never change plan geometry."""
    import numpy as np

    # Sample once per wheel model before instancing. Signed axis permutations
    # preserve the cell lattice. Ignore vertices grazing cell faces so exact
    # contact and small floating point errors are not reported as penetration.
    vertices = np.vstack([v[:, :3] for _, v, _ in meshes])
    points = (vertices @ rotation.T + offset) * 4
    cells = np.rint(points)
    inside = (np.abs(points - cells) < 0.4999).all(axis=1)
    samples = np.unique(cells[inside].astype("i8"), axis=0)
    for root, index, placement in copies:
        axes = BY_DIRECTION[placement.forward, placement.up]
        columns = [abs(axis) - 1 for axis in axes]
        world = samples[:, columns] * np.sign(axes) + placement.pivot
        seen = {(root.name, index)}  # The tyre is attached to its own suspension.
        for sample in world.tolist():
            cell = tuple(sample)
            for other in parts:
                hit = other.cells.get(cell)
                if hit is None or (other.name, hit) in seen:
                    continue
                seen.add((other.name, hit))
                yield {
                    "root": root.name,
                    "index": index,
                    "other_root": other.name,
                    "other_index": hit,
                    "cell": sample,
                }


def _seat_shafts(pieces, shafts, mesh_data):
    """Share the available overlap between joints, including the housing."""
    stages = []
    for path, _, rotation, offset in pieces:
        if path not in shafts and path != pieces[0][0]:
            continue
        heights = [v[:, :3] @ rotation[1] for _, v, _ in mesh_data[path]]
        top = max(h.max() for h in heights)
        if path in shafts:
            pivot, fraction = shafts[path]
            stages.append((offset, top, top - min(h.min() for h in heights), fraction))
        else:
            housing = offset[1] + top
    if stages:
        end = min(housing, pivot)
        overlap = end + sum(s[2] for s in stages) - pivot
        for offset, top, height, fraction in stages:
            end += height
            offset[1] = end - fraction * overlap - top


def _placements(parts, sdk, mesh_data=None, selected=None, glazing=None):
    import numpy as np

    if mesh_data is None:
        mesh_data = {}
    grouped = defaultdict(list)
    for plan in parts:
        if plan.progress:
            raise ValueError("SDK renders require completed placements")
        for index, p in enumerate(plan.parts):
            if selected is None or index in selected[plan.name]:
                grouped[p.kind].append((plan, index, p))
    for kind, copies in grouped.items():
        if kind is None:
            from .blueprint import markers

            sdk.notes.add(
                f"{len(copies)} unknown block pivots marked with magenta diamonds"
            )
            mesh_data[None] = markers()
            yield (
                "Missing",
                None,
                {},
                np.array(
                    [[*p.origin, -1, 0, 1, *np.eye(3).flat] for _, _, p in copies],
                    dtype="f4",
                ),
            )
            continue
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
                mesh_data[path] = (
                    sdk.packaged[path][1]
                    if path in getattr(sdk, "packaged", {})
                    else list(_mesh(path))
                )
                if not mesh_data[path]:
                    raise ValueError(f"No visual mesh for {kind!r}")
            outer = _rotation(side)
            rot = outer @ _rotation(xyz(transform["Rotation"])) * transform["Scale"]
            offset = outer @ xyz(transform["Translation"])
            pieces.append((path, slots, rot, offset))
            if isinstance(slots, str):
                plates.extend(v[:, :3] @ rot.T + offset for _, v, _ in mesh_data[path])
        shafts = getattr(sdk, "shafts", {})
        if any(path in shafts for path, *_ in pieces):
            _seat_shafts(pieces, shafts, mesh_data)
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
        # GPU upload consumes each mesh on the first yield. Project all
        # instances of shared composite surfaces while their vertices exist.
        if glazing is not None:
            for path, _, rot, offset in pieces:
                glazing.add(copies, mesh_data[path], rot, offset + correction)
        for path, slots, rot, offset in pieces:
            shaft = shafts[path] if path in shafts else None
            if path in sdk.wheel_meshes and not hasattr(copies[0][2], "rotation"):
                sdk.wheel_contacts.extend(
                    _wheel_contacts(
                        parts, copies, mesh_data[path], rot, offset + correction
                    )
                )
            instances = []
            for _, _, p in copies:
                if hasattr(p, "rotation"):
                    pose, base, hsv = p.rotation, p.origin, p.hsv
                else:
                    axes = BY_DIRECTION[p.forward, p.up]
                    pose = np.array([np.eye(3)[abs(d) - 1] * np.sign(d) for d in axes])
                    base, hsv = np.array(p.pivot) * 0.25, PAINT[p.paint]
                local = offset + correction
                if shaft:
                    travel = getattr(p, "extension", 0)
                    if (
                        type(travel) not in (int, float)
                        or not math.isfinite(travel)
                        or travel < -0.01
                    ):
                        raise ValueError("Invalid piston travel")
                    local = local + np.array((0, max(0, travel) * shaft[1], 0))
                origin = base + pose @ local
                instances.append(
                    [
                        *origin,
                        *colorsys.hsv_to_rgb(*hsv),
                        *(pose @ rot).T.flat,
                    ]
                )
            yield kind, path, slots, np.array(instances, dtype="f4")


def check_glazing(plans, sdk=None, *, required=True):
    """Run the same projection check without a GPU, textures or image output."""
    check = Glazing(plans)
    if check.pairs:
        location = sdk or os.environ.get("GRIDFORGE_SDK")
        if not location or not find_spec("numpy") or not find_spec("assimp_py"):
            message = "Glazing checks need the Mod SDK and the render extra"
            if required:
                raise ValueError(message)
            return {
                "ok": None,
                "skipped": message,
                "pairs": len(check.pairs),
                "issues": [],
            }
        source = SDK(location, geometry_only=True)
        for _ in _placements(plans, source, selected=check.selected, glazing=check):
            pass
    return check.report()


def _axes(yaw, pitch):
    import numpy as np

    y, p = map(math.radians, (yaw, pitch))
    eye = np.array([math.sin(y) * math.cos(p), math.sin(p), -math.cos(y) * math.cos(p)])
    right = np.array([-math.cos(y), 0, -math.sin(y)])
    axes = np.stack((right, np.cross(eye, right), -eye))

    return axes, eye


def _camera(points, yaw, pitch, aspect):
    import numpy as np

    axes, eye = _axes(yaw, pitch)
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


def _lamps(sdk, plans):
    """Place lights at model dummies. The cone points along local -Z."""
    from .rotation import rotate

    for plan in plans:
        for part in plan.parts:
            if part.kind not in sdk.emitters:
                continue
            point, strength, cone = sdk.emitters[part.kind]
            axes = BY_DIRECTION[part.forward, part.up]
            pos = tuple(a * 0.25 + b for a, b in zip(part.pivot, rotate(point, axes)))
            yield (
                (*pos, strength / 100),
                (*rotate((0, 0, -1), axes), math.cos(cone / 2) if cone else -1),
            )


@dataclass
class _Scene:
    points: object
    shader: object
    draws: list
    shadows: object
    lamps: bool
    shadow_finish: str | None = None

    def shade(self, ctx, finish):
        """View-independent. Clay casts opaque glass shadows, studio does not."""
        import moderngl as gl

        if finish != "silhouette" and self.shadow_finish != finish:
            self.shadows.use()
            ctx.enable(gl.DEPTH_TEST)
            ctx.clear(depth=1)
            ctx.polygon_offset = (1.5, 1)
            for glass, decal, _, vao, _, count, *_ in self.draws:
                if not decal and (not glass or finish == "clay"):
                    vao.render(instances=count)
            ctx.polygon_offset = (0, 0)
            self.shadow_finish = finish
        self.shadows.depth_attachment.use(3)


def _upload(ctx, sdk, plans, resolution, sun, lamps, selected=None, pane_check=None):
    """Upload once. Vertex arrays retain the shared mesh and instance buffers."""
    import numpy as np

    from ._shading import DEPTH, SURFACE, VERTEX

    shader = ctx.program(vertex_shader=VERTEX, fragment_shader=SURFACE)
    depth = ctx.program(vertex_shader=VERTEX, fragment_shader=DEPTH)
    maps = {}

    def texture(key, default):
        if key not in maps:
            if isinstance(key, (Path, tuple)):
                image = (
                    _dds(key, resolution)
                    if isinstance(key, Path)
                    else sdk.armor_atlas(*key, resolution, _dds)
                )
                tex = ctx.texture(image.size, 4, image.tobytes())
                tex.build_mipmaps()
                tex.anisotropy = 4
            else:
                tex = ctx.texture((1, 1), 4, bytes(default))
            maps[key] = tex
        return maps[key]

    channels = (
        (
            ("ColorMetalTexture", (135, 135, 135, 80)),
            ("NormalRoughnessTexture", (128, 128, 255, 140)),
            ("ExtensionsTexture", (255, 0, 0, 255)),
        )
        if not sdk.geometry_only
        else ()
    )
    meshes = {}
    draws = []
    corners = []
    mesh_data = {}
    for kind, path, slots, instances in _placements(
        plans, sdk, mesh_data, selected, pane_check
    ):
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
            material = sdk.materials.get(key, {}) if not sdk.geometry_only else {}
            textures = []
            for channel, default in channels:
                if isinstance(slots, str):
                    textures.append(texture((key, channel), default))
                    continue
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
            glass = not sdk.geometry_only and (
                "FresnelTightness" in material
                or "glass" in name.lower()
                or "transparent" in name.lower()
            )
            decal = "decal" in name.lower()
            draws.append(
                (
                    glass,
                    decal,
                    shaded,
                    shadow,
                    textures,
                    len(instances),
                    sdk.armor_period(key)
                    if not sdk.geometry_only and isinstance(slots, str)
                    else (0, 0),
                    material.get("FresnelTightness", 1.0),
                    kind in sdk.emitters
                    and name in ("EmissiveWhite", "EmissiveColorable"),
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
    light, direction = _camera(points, *sun, 1)
    lights = list(_lamps(sdk, plans)) if lamps else []
    if lights:
        sdk.notes.add(
            "Local lights use SDK anchors, estimated cones and intensity without local shadows"
        )
    if len(lights) > 32:
        sdk.notes.add("Only the first 32 local lights are shown")
    shader["lightCount"].value = min(len(lights), 32)
    data = np.zeros((32, 2, 4), dtype="f4")
    data[: min(32, len(lights))] = np.asarray(lights[:32]).reshape(-1, 2, 4)
    for i, key in enumerate(("lamp", "beam")):
        shader[key].write(data[:, i].tobytes())
    target = ctx.depth_texture((2048, 2048))
    target.repeat_x = target.repeat_y = False
    shadows = ctx.framebuffer(depth_attachment=target)
    depth["camera"].write(light.T.astype("f4").tobytes())
    shader["lightCamera"].write(light.T.astype("f4").tobytes())
    shader["light"].value = tuple(direction)
    for n, key in enumerate(("cm", "nr", "extra", "shadows")):
        shader[key].value = n

    return _Scene(points, shader, draws, shadows, lamps)


class _Frame:
    """Size-dependent render targets. Resizing leaves scene data intact."""

    def __init__(self, ctx, size):
        from ._shading import CONTACT, QUAD

        self.ctx = ctx
        self.frame = ctx.simple_framebuffer(size, samples=4)
        z = ctx.depth_texture(size)
        z.compare_func = ""
        z.repeat_x = z.repeat_y = False
        picture = ctx.texture(size, 4)
        self.resolved = ctx.framebuffer([picture], z)
        # Accumulate optical thickness additively against the opaque depth buffer.
        # A window behind another window must survive instance and material order.
        panes = ctx.texture(size, 4, dtype="f2")
        self.glazing = ctx.framebuffer([panes], z)
        contact = ctx.program(vertex_shader=QUAD, fragment_shader=CONTACT)
        contact["depth"].value = 0
        contact["picture"].value = 1
        contact["panes"].value = 2
        self.quad = ctx.vertex_array(contact, [])
        self.result = ctx.framebuffer([ctx.texture(size, 4)])

    def draw(self, scene, matrix, eye, perspective, finish):
        import moderngl as gl
        import numpy as np

        ctx = self.ctx
        frame, resolved, glazing = self.frame, self.resolved, self.glazing
        shader = scene.shader
        scene.shade(ctx, finish)
        shader["finish"].value = {"studio": 0, "clay": 1, "silhouette": 2}[finish]
        ctx.blend_func = gl.ONE, gl.ONE
        ctx.depth_func = "<="
        shader["perspective"].value = perspective
        shader["camera"].write(matrix.T.astype("f4").tobytes())
        shader["eye"].value = tuple(eye)
        frame.use()
        frame.clear(0.058, 0.078, 0.11)
        ctx.disable(gl.BLEND)
        ctx.enable(gl.DEPTH_TEST)

        def draw_group(transparent):
            for (
                glass,
                decal,
                vao,
                _,
                textures,
                count,
                period,
                fresnel,
                lens,
            ) in scene.draws:
                glass = glass and finish == "studio"
                if glass != transparent or (decal and finish != "studio"):
                    continue
                shader["glass"].value = glass
                shader["fresnel"].value = fresnel
                shader["lens"].value = (1 if scene.lamps else -1) if lens else 0
                shader["armorPeriod"].value = period
                shader["decal"].value = decal
                for i, tex in enumerate(textures if finish == "studio" else ()):
                    tex.use(i)
                vao.render(instances=count)

        draw_group(False)
        ctx.copy_framebuffer(resolved, frame)
        if finish == "silhouette":
            return resolved
        glazing.use()
        glazing.depth_mask = False
        glazing.clear(0, 0, 0, 0)
        if finish == "studio" and any(d[0] for d in scene.draws):
            ctx.enable(gl.BLEND)
            draw_group(True)
        self.result.use()
        ctx.disable(gl.DEPTH_TEST | gl.BLEND)
        resolved.depth_attachment.use(0)
        resolved.color_attachments[0].use(1)
        glazing.color_attachments[0].use(2)
        contact = self.quad.program
        contact["inverseCamera"].write(np.linalg.inv(matrix).T.astype("f4").tobytes())
        self.quad.render(vertices=3)
        return self.result


def _studio(
    ctx,
    sdk,
    plans,
    cameras,
    width,
    resolution,
    perspective,
    sun,
    lamps,
    finish,
    selected,
    pane_check,
):
    from PIL import Image

    scene = _upload(ctx, sdk, plans, resolution, sun, lamps, selected, pane_check)
    size = (width, width * 2 // 3)
    frame = _Frame(ctx, size)
    for camera in cameras:
        aspect = size[0] / size[1]
        matrix, eye = (
            _perspective(camera, aspect)
            if perspective
            else _camera(scene.points, *camera, aspect)
        )
        result = frame.draw(scene, matrix, eye, perspective, finish)
        yield Image.frombytes("RGB", size, result.read(alignment=1)).transpose(
            Image.Transpose.FLIP_TOP_BOTTOM
        )


def _inputs(
    data,
    catalog,
    sdk,
    root,
    align,
    network,
    steer,
    compression,
    door_open,
    sun,
    geometry_only,
    reader=None,
):
    location = sdk or os.environ.get("GRIDFORGE_SDK")
    if not location:
        raise ValueError("Supply --sdk or GRIDFORGE_SDK with the Mod SDK folder")
    if len(sun) != 2 or not math.isfinite(sun[0]) or not -90 <= sun[1] <= 90:
        raise ValueError("Supply finite sun yaw and elevation in [-90,90]")
    source = SDK(
        location,
        steer=steer,
        compression=compression,
        door_open=door_open,
        geometry_only=geometry_only,
    )
    native = isinstance(data, dict) and data.get("format") == "gridforge-blueprint-1"
    if native:
        from .blueprint import scene

        if network:
            raise ValueError("Network checks require an occupancy plan")
        name, plans = "Blueprint", scene(data, catalog, align)
        source.notes.add(
            "Native transforms with completed meshes. Equipment state and lamps are not simulated."
        )
        source.notes.add(data["report"]["catalogue"])
    else:
        if align is not None:
            raise ValueError("--align requires a native blueprint")
        name, plans, _ = parse(data, catalog)
        validate_roots(plans)
    if root is not None:
        plans = [p for p in plans if p.name == root]
        if not plans:
            raise ValueError(f"Unknown root {root!r}")
    if getattr(plans[0].catalog, "profile", None):
        from ._mod_mesh import prepare

        prepare(source, plans, reader)
    selected = flow = None
    if network:
        from .logistics import logistics

        flow = logistics(plans, sdk=location)
        selected = {
            r["root"]: {device["index"] for device in r["devices"]}
            for r in flow["roots"]
        }
        if not any(selected.values()):
            raise ValueError("No recognised conveyor equipment on selected roots")
    return source, name, plans, native, selected, flow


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
    steer=0,
    compression=0,
    door_open=0,
    sun=(-32, 45),
    lamps=True,
    finish="studio",
    network=False,
    align=None,
    reader=None,
):
    if finish not in ("studio", "clay", "silhouette"):
        raise ValueError("Choose studio, clay or silhouette")
    lamps = lamps and finish == "studio"
    source_hash = sha256(Path(path).read_bytes()).hexdigest()
    source, name, plans, native, selected, flow = _inputs(
        read(path),
        catalog,
        sdk,
        root,
        align,
        network,
        steer,
        compression,
        door_open,
        sun,
        finish != "studio",
        reader,
    )
    lamps = lamps and not native
    cameras = DEFAULT_VIEWS if views is None else views
    if look is not None:
        # Retain the Python API for one eye/target pair.
        cameras = look if len(look) and isinstance(look[0], (list, tuple)) else [look]
        if (
            views is not None
            or not 1 <= len(cameras) <= 32
            or any(
                not isinstance(row, (tuple, list))
                or len(row) != 6
                or any(
                    type(x) not in (int, float)
                    or not math.isfinite(x)
                    or abs(x) > 2**31
                    for x in row
                )
                or math.dist(row[:3], row[3:]) < 0.001
                for row in cameras
            )
        ):
            raise ValueError(
                "Supply 1 to 32 distinct finite eye and target cell pairs without --view"
            )
    elif not 1 <= len(cameras) <= 32 or any(
        not math.isfinite(y) or not -90 <= p <= 90 for y, p in cameras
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
    cols = math.ceil(math.sqrt(len(cameras))) if len(cameras) != 8 else 2
    w = min(540, width)
    h = w * 2 // 3
    board = Image.new(
        "RGB", (w * cols, (h + 24) * math.ceil(len(cameras) / cols)), "#111a24"
    )
    draw = ImageDraw.Draw(board)
    files = []
    pane_check = None if network or native else Glazing(plans)
    try:
        ctx = moderngl.create_standalone_context()
    except Exception as error:
        raise ValueError(
            f"Cannot create an offscreen OpenGL 3.3 context: {error}"
        ) from error
    try:
        for i, image in enumerate(
            _studio(
                ctx,
                source,
                plans,
                cameras,
                width,
                resolution,
                look is not None,
                sun,
                lamps,
                finish,
                selected,
                pane_check,
            )
        ):
            file = f"view-{i + 1:02}.png"
            image.save(folder / file, compress_level=2)
            x, y = i % cols * w, i // cols * (h + 24)
            board.paste(image.resize((w, h), Image.Resampling.LANCZOS), (x, y + 24))
            if look is not None:
                label = f"{i + 1:02}    PERSPECTIVE"
                files.append({"file": file, "look": cameras[i]})
            else:
                yaw, pitch = cameras[i]
                label = f"{i + 1:02}    YAW {yaw:g}    ELEV {pitch:g}"
                files.append({"file": file, "yaw": yaw, "elevation": pitch})
            if finish != "studio":
                label += "    " + finish.upper()
            draw.text((x + 10, y + 5), label, fill="#70efce")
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
    glazing = pane_check.report() if pane_check else None
    if glazing and (not glazing["ok"] or glazing["partial_contacts"]):
        source.notes.add(
            "Separated sloped window meshes. Review glazing gaps and partial contacts before export."
        )
    if source.wheel_contacts:
        source.notes.add(
            "Wheel mesh vertices enter occupied block cells. Inspect wheel_contacts "
            "for potential interference, not confirmed collisions"
        )
    report = {
        "name": name,
        "root": root,
        "views": files,
        "parts": sum(len(p.parts) for p in plans),
        "wheel_contacts": source.wheel_contacts,
        "glazing": glazing,
        "catalog": fingerprint(plans[0].catalog),
        "build": plans[0].catalog.build,
        "source_sha256": source_hash,
        **({"align": align} if native else {}),
        "width": width,
        "finish": finish,
        "texture_limit": resolution if finish == "studio" else None,
        "lighting": {
            "sun": list(sun),
            "lamps": lamps,
            "active_lights": min(32, len(list(_lamps(source, plans)))) if lamps else 0,
        },
        "pose": {
            "steer_degrees": steer,
            "compression_cells": compression,
            "door_open": door_open,
        },
        "notes": sorted(source.notes),
        "mode": {
            "studio": "SDK meshes, approximate studio materials and lighting",
            "clay": "SDK meshes, neutral opaque surfaces without decals",
            "silhouette": "SDK meshes, opaque unlit outline without decals",
        }[finish],
    }
    if selected is not None:
        report["parts"] = sum(map(len, selected.values()))
        report["network"] = {
            "rows": {name: sorted(rows) for name, rows in selected.items()},
            "ok": flow["ok"],
            "issues": flow["issues"],
        }
    (folder / "render.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    return dict(report, sheet=str(folder / "sheet.png"))
