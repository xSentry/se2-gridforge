"""Proper integer rotations. Each signed index maps a local axis to an output row."""

from itertools import permutations, product

DIRECTION = {"Left": -1, "Right": 1, "Down": -2, "Up": 2, "Forward": -3, "Backward": 3}
ALIASES = {
    "Forward_Up": "N",
    "Right_Up": "E",
    "Backward_Up": "S",
    "Left_Up": "W",
    "Down_Forward": "D",
    "Up_Backward": "U",
    "Forward_Right": "R",
    "Forward_Left": "L",
}


def rotations():
    names = {axis: name for name, axis in DIRECTION.items()}
    for perm in permutations((1, 2, 3)):
        swaps = sum(x > y for i, x in enumerate(perm) for y in perm[i + 1 :])
        for signs in product((1, -1), repeat=3):
            if (-1) ** swaps * signs[0] * signs[1] * signs[2] != 1:
                continue
            axes = tuple(a * s for a, s in zip(perm, signs))
            forward = names[-(perm.index(3) + 1) * signs[perm.index(3)]]
            up = names[(perm.index(2) + 1) * signs[perm.index(2)]]
            key = f"{forward}_{up}"
            yield ALIASES.get(key, key), (forward, up, axes)


POSE = dict(rotations())
BY_DIRECTION = {(f, u): axes for f, u, axes in POSE.values()}


def rotate(point, axes):
    return tuple(point[abs(axis) - 1] * (1 if axis > 0 else -1) for axis in axes)
