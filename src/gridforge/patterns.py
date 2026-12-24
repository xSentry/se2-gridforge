from .plan import CUBE, DOOR, FLOOR, LIGHT, WALL

GLASS = "WindowFlat250"
RAIL = "Handrail250"
POST = "InteriorWallPillarCurvedThin250"
CABLE = "CableStraight250"


def rail(p, x, y, z, n, pose="N", paint="Red"):
    if pose not in ("N", "E") or type(n) is not int or n <= 0:
        raise ValueError("Use a positive rail count and pose N or E")
    for i in range(n):
        p.put(
            RAIL,
            x + (10 * i if pose == "E" else 0),
            y,
            z + (10 * i if pose == "N" else 0),
            paint,
            pose,
        )


def foundation(p):
    for kind, _, _, _, _, (x, y, z), _ in p.parts.copy():
        if kind == FLOOR and y == -1:
            p.put("ArmorSlab50Light", x, -3, z, "Coal", "D")


def plinth(p, x, z, width, depth, paint="Coal"):
    p.deck(x, -1, z, width, depth, paint)


def step(p, x, z):
    p.put("ArmorSlab50Light", x, -3, z, "Steel", "D")


def bollard(p, x, z, paint):
    for y in range(0, 6, 2):
        p.put(CUBE, x, y, z, paint if y == 4 else "Coal")
    p.put(LIGHT, x, 5, z - 1)


def room(p, left, front, span, depth, entrance, exit_x, color, windows):
    """Through-room with service exit, threshold controls, lights and a fascia."""
    b = p.put
    back = front + 10 * depth
    right = left + 10 * span
    for x in range(left, right, 10):
        if x == entrance:
            b(DOOR, x, 0, front - 2, "Steel")
        else:
            b(GLASS if x in windows else WALL, x, 0, front - 1, color)
        b(
            DOOR if x == exit_x else WALL,
            x,
            0,
            back,
            "Steel" if x == exit_x else "Coal",
            "S",
        )
        b(LIGHT, x + 3, 9, back - 1, "Steel")
        b("ArmorSlab25Light", x, 10, front - 10, color, "D")
        if color == "Amber":
            b("NeonTubeFlat250", x, 10, front - 11, color)
        if x != exit_x:
            b(CABLE, x, 6, back + 1, color, "S")
    for z in range(front, back, 10):
        b(WALL, left - 1, 0, z, "Coal", "W")
        b(GLASS if z == front else WALL, right, 0, z, color, "E")
    p.deck(left, 10, front, span, depth)
    for x in (left, right - 2):
        b(POST, x, 0, front - 10, color)
    b(
        "ControlPanel25",
        entrance + 10 if color == "Red" else entrance - 4,
        5,
        front - 2,
        "Amber",
    )
    b("ControlPanel25", exit_x - 1, 5, back + 1, "Amber", "S")
    b(LIGHT, entrance + 3, 9, front - 3)
    b(LIGHT, exit_x + 3, 9, back + 2, "Steel", "S")
