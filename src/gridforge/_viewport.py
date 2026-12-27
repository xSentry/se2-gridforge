"""Camera and window controls for the optional SDK renderer."""

import math
import struct
from functools import lru_cache

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from ._shading import QUAD
from .render import _axes, _Frame

FINISHES = ("studio", "clay", "silhouette")
PRESETS = {"Iso": (35, 22), "Front": (0, 0), "Side": (90, 0), "Top": (0, 90)}
# Vertical half-angle, shared by fit, pan, zoom and projection.
TAN = math.tan(math.radians(25))


class Camera:
    """Orbit a point in metres. Height is the span at the focus plane."""

    def __init__(self):
        self.yaw, self.pitch = PRESETS["Iso"]
        self.perspective = False

    def fit(self, points, aspect):
        axes, _ = _axes(self.yaw, self.pitch)
        projected = points @ axes.T
        low, high = projected.min(0), projected.max(0)
        centre = (low + high) / 2
        self.target = centre @ axes
        self.radius = max(0.01, np.linalg.norm(high - low) / 2)
        offsets = projected - centre
        half = np.maximum(abs(offsets[:, 0]) / aspect, abs(offsets[:, 1]))
        if self.perspective:
            # Front corners need more room than equally wide rear corners.
            half = half - offsets[:, 2] * TAN
        self.height = max(0.01, float(half.max()) * 2.26)

    def orbit(self, dx, dy):
        self.yaw = (self.yaw + dx * 0.35) % 360
        self.pitch = min(90, max(-90, self.pitch + dy * 0.35))

    def pan(self, dx, dy, pixels):
        axes, _ = _axes(self.yaw, self.pitch)
        self.target += (axes[1] * dy - axes[0] * dx) * (self.height / pixels)

    def zoom(self, steps, dx, dy, pixels):
        old = self.height
        self.height = min(
            self.radius * 100, max(0.01, old * 0.85 ** max(-50, min(50, steps)))
        )
        # Keep the point under the cursor fixed on the focus plane.
        factor = 1 - old / self.height
        self.pan(dx * factor, dy * factor, pixels)

    def matrix(self, aspect):
        axes, eye = _axes(self.yaw, self.pitch)
        view = np.eye(4)
        view[:3, :3] = axes
        view[:3, 3] = -axes @ self.target
        half = self.height / 2
        if not self.perspective:
            scale = np.diag([1 / (aspect * half), 1 / half, 1 / (self.radius * 3), 1])
            return scale @ view, eye
        distance = half / TAN
        view[2, 3] += distance
        near, far = min(0.03, distance / 10), distance + self.radius * 3
        projection = np.zeros((4, 4))
        projection[0, 0], projection[1, 1] = 1 / (aspect * TAN), 1 / TAN
        projection[2, 2] = (far + near) / (far - near)
        projection[2, 3] = -2 * near * far / (far - near)
        projection[3, 2] = 1
        return projection @ view, self.target + eye * distance


def focus(resolved, matrix, x, y):
    """Read just one opaque depth sample, with a top-left input origin."""
    width, height = resolved.size
    x, y = int(x), height - 1 - int(y)
    if not (0 <= x < width and 0 <= y < height):
        return None
    (depth,) = struct.unpack(
        "f",
        resolved.read(viewport=(x, y, 1, 1), components=1, attachment=-1, dtype="f4"),
    )
    if depth >= 1:
        return None
    point = np.linalg.solve(
        matrix, [(2 * x + 1) / width - 1, (2 * y + 1) / height - 1, depth * 2 - 1, 1]
    )
    return point[:3] / point[3]


@lru_cache(maxsize=8)
def _font(size, bold=False):
    try:
        return ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", size)
    except OSError:
        return ImageFont.load_default(size=size)


def toolbar(width, scale, finish, perspective, index, total, status):
    """Two thin UI strips in one texture. The model stays on the GPU."""
    bar = round(54 * scale)
    foot = round(32 * scale)
    image = Image.new("RGB", (width, bar + foot), "#0a131e")
    d = ImageDraw.Draw(image)
    buttons = []
    mint = "#70efce"
    ink = "#dce9f3"
    muted = "#a0b7cb"
    font = _font(round(14 * scale), True)
    small = _font(round(13 * scale))
    x = 16 * scale

    def button(label, action, active=False):
        nonlocal x
        end = x + d.textlength(label, font) + 24 * scale
        box = (round(x), round(10 * scale), round(end), round(44 * scale))
        d.rounded_rectangle(
            box, radius=round(6 * scale), fill=mint if active else "#1b2c3e"
        )
        d.text(
            ((x + end) / 2, bar / 2),
            label,
            font=font,
            anchor="mm",
            fill="#092529" if active else ink,
        )
        buttons.append((box, action))
        x = end + 4 * scale

    if width >= 1060 * scale:
        # Three faces of the GridForge mark.
        for points, color in [
            ([(0, 7), (13, 0), (26, 7), (13, 14)], "#ffd179"),
            ([(0, 10), (12, 17), (12, 31), (0, 24)], "#ffab39"),
            ([(14, 17), (26, 10), (26, 24), (14, 31)], "#ce6a26"),
        ]:
            d.polygon(
                [(x + a * scale, (12 + b) * scale) for a, b in points], fill=color
            )
        d.text(
            (x + 36 * scale, bar / 2),
            "GridForge",
            font=_font(round(18 * scale), True),
            anchor="lm",
            fill=ink,
        )
        x += 148 * scale
    for i, mode in enumerate(FINISHES, 1):
        button(f"{i}  {mode.title()}", mode, mode == finish)
    x += 14 * scale
    for label in PRESETS:
        button(label, label)
    button("Perspective" if perspective else "Ortho", "projection", perspective)
    button("Fit", "fit")
    button("Reload", "reload")
    if total > 1:
        x = width - 152 * scale
        button("<", "previous")
        d.text(
            (width - 84 * scale, bar / 2),
            f"{index + 1} / {total}",
            font=small,
            anchor="mm",
            fill=ink,
        )
        x = width - 52 * scale
        button(">", "next")

    hint = "Drag  Orbit       Right drag  Pan       Wheel  Zoom       Double-click  Focus       F  Fit       P  Projection       R  Reload       Drop files to add models"
    d.line((0, bar, width, bar), fill="#24384b")
    d.text(
        (16 * scale, bar + foot / 2),
        status or hint,
        font=small,
        anchor="lm",
        fill="#ffd179" if status else muted,
    )
    return image, buttons, bar, foot


BLIT = """
#version 330
uniform sampler2D source;
in vec2 uv;
out vec4 color;
void main() { color = texture(source, uv); }
"""


class Viewport:
    def __init__(self, ctx, finish, total):
        self.ctx = ctx
        self.camera = Camera()
        self.finish = finish
        self.total = total
        self.index = 0
        self.status = ""
        self.frame = None
        self.controls = None
        self.blit = ctx.vertex_array(
            ctx.program(vertex_shader=QUAD, fragment_shader=BLIT), []
        )

    def resize(self, width, height, dpi):
        # Keep the controls accessible on narrow windows and high DPI displays.
        scale = min(max(1, dpi), width / (990 if self.total > 1 else 832), height / 300)
        self.size = width, height
        self.scale = scale
        self.update_controls()
        self.area = width, height - self.bar - self.foot
        self.aspect = width / self.area[1]
        if self.frame is None or self.frame.frame.size != self.area:
            self.frame = _Frame(self.ctx, self.area)

    def update_controls(self):
        image, self.buttons, self.bar, self.foot = toolbar(
            self.size[0],
            self.scale,
            self.finish,
            self.camera.perspective,
            self.index,
            self.total,
            self.status,
        )
        self.controls = self.ctx.texture(
            image.size, 3, image.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes()
        )

    def hit(self, x, y):
        for (x0, y0, x1, y1), action in self.buttons:
            if x0 <= x <= x1 and y0 <= y <= y1:
                return action
        return None

    def action(self, action):
        if action in FINISHES:
            self.finish = action
        elif action == "projection":
            self.camera.perspective = not self.camera.perspective
        elif action in PRESETS or action == "fit":
            if action in PRESETS:
                self.camera.yaw, self.camera.pitch = PRESETS[action]
            self.camera.fit(self.scene.points, self.aspect)
        self.update_controls()

    def draw(self, screen):
        self.matrix, eye = self.camera.matrix(self.aspect)
        result = self.frame.draw(
            self.scene, self.matrix, eye, self.camera.perspective, self.finish
        )
        screen.use()
        self.ctx.disable(gl.DEPTH_TEST | gl.BLEND)
        width, height = self.size
        # The model covers the unused half of each toolbar copy.
        self.controls.use(0)
        for y in (0, height - self.bar - self.foot):
            self.ctx.viewport = (0, y, width, self.bar + self.foot)
            self.blit.render(vertices=3)
        self.ctx.viewport = (0, self.foot, *self.area)
        result.color_attachments[0].use(0)
        self.blit.render(vertices=3)
        self.ctx.viewport = (0, 0, width, height)
