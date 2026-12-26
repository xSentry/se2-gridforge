from gridforge import CUBE, DOOR, LIGHT, WALL, Plan


def threshold():
    p = Plan("Threshold")
    p.deck(-15, -1, -5, 3, 2)
    p.put(DOOR, -5, 0, 0, "Steel")
    p.put(WALL, -15, 0, 0, "Red")
    p.put("WindowFlat250", 5, 0, 0)
    p.put(WALL, -15, 0, 1, "Coal", "E")
    p.put("Battery150", -14, 0, 2, "Steel")
    p.put("CableStraight250", -15, 5, -1, "Steel")
    p.put("ControlPanel25", -6, 5, -2, "Amber")
    p.put(LIGHT, -4, 9, -1, "Steel")
    p.put(LIGHT, 2, 9, -1, "Steel")
    p.put("Handrail250", 14, 0, 1, "Red")
    p.deck(-15, 10, -3, 2, 1)
    for x in range(-15, 5, 2):
        p.put(CUBE, x, 10, -5, "Red" if x < -9 else "Coal")
    for y in range(0, 10, 2):
        p.put(CUBE, -15, y, -5, "Amber" if y == 6 else "Coal")
    return p


if __name__ == "__main__":
    threshold().export()
