"""A small RGB rasterizer for GridForge's projected convex faces only."""

from math import ceil
from struct import pack
from zlib import compress, crc32

WIDTH, HEIGHT = 1200, 800
# Five rows of three-bit strokes per glyph for the view captions.
_FONT = {
    "A": "25755",
    "/": "11244",
    "F": "74744",
    "R": "65655",
    "O": "75557",
    "N": "57775",
    "T": "72222",
    "S": "74717",
    "I": "72227",
    "D": "65556",
    "E": "74647",
    "P": "75644",
    "M": "57755",
    "C": "74447",
    "Y": "55222",
    "X": "55255",
    "Z": "71247",
    "+": "02720",
    "-": "00700",
    " ": "00000",
    "=": "07070",
    "0": "75557",
    "1": "26227",
    "2": "71747",
    "3": "71717",
    "4": "55711",
    "5": "74717",
    "6": "74757",
    "7": "71122",
    "8": "75757",
    "9": "75717",
}


def _chunk(kind, payload):
    return pack(">I", len(payload)) + kind + payload + pack(">I", crc32(kind + payload))


class Sheet:
    def __init__(self, width=WIDTH, height=HEIGHT):
        self.width = width
        self.rows = [bytearray(b"\x11\x1a\x24" * width) for _ in range(height)]

    def _span(self, x, y, n, color):
        self.rows[y][x * 3 : (x + n) * 3] = color * n

    def label(self, x, y, text):
        for char in text:
            for j, row in enumerate(_FONT[char]):
                for i, bit in enumerate((4, 2, 1)):
                    if int(row) & bit:
                        for k in range(3):
                            self._span(x + 3 * i, y + 3 * j + k, 3, b"\x70\xef\xce")
            x += 12

    def tile(self, index, name, cut):
        self.x = 600 * (index % 2)
        self.y = 400 * (index // 2)
        self.label(self.x + 18, self.y + 15, name.upper())
        level = f"Y={cut}"
        self.label(self.x + 582 - 12 * len(level), self.y + 15, level)
        for j in (0, 399):
            self._span(self.x, self.y + j, 600, b"\x39\x4c\x5f")
        for j in range(400):
            self._span(self.x, self.y + j, 1, b"\x39\x4c\x5f")

    def face(self, points, color, stroke, edges):
        # Geometry has already been framed inside the 1200 x 800 SVG.
        vertices = [(self.x + x / 2, self.y + y / 2) for x, y in points]
        self.polygon(vertices, color, stroke, edges)

    def polygon(self, vertices, color, stroke="#000000", edges=()):
        spans = list(zip(vertices[-1:] + vertices[:-1], vertices))
        rgb = bytes.fromhex(color[1:])
        ink = bytes.fromhex(stroke[1:])
        ys = [y for _, y in vertices]
        for j in range(ceil(min(ys) - 0.5), ceil(max(ys) - 0.5)):
            y = j + 0.5
            xs = [
                x1 + (x2 - x1) * (y - y1) / (y2 - y1)
                for (x1, y1), (x2, y2) in spans
                if (y1 <= y < y2) or (y2 <= y < y1)
            ]
            if xs:
                start, end = ceil(min(xs) - 0.5), ceil(max(xs) - 0.5)
                self._span(start, j, end - start, rgb)
        for edge in edges:
            (x, y), (u, v) = spans[edge]
            n = max(1, ceil(max(abs(u - x), abs(v - y))))
            for t in range(n + 1):
                self._span(
                    int(x + t * (u - x) / n + 0.5),
                    int(y + t * (v - y) / n + 0.5),
                    1,
                    ink,
                )

    def png(self):
        header = pack(">IIBBBBB", self.width, len(self.rows), 8, 2, 0, 0, 0)
        data = b"".join(b"\0" + row for row in self.rows)
        return (
            b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", header)
            + _chunk(b"IDAT", compress(data))
            + _chunk(b"IEND", b"")
        )
