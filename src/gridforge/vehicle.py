"""Wheel placement from the original 10-cell-wide chassis."""


def axle(plan, x, y, z, paint="Coal", *, left_first=False):
    """x is the chassis centre line. z is the lower edge of the wheel modules."""
    if not plan.dynamic:
        raise ValueError("An axle needs a dynamic plan")
    wheels = ((x + 5, "S"), (x - 6, "N"))
    for lower, pose in reversed(wheels) if left_first else wheels:
        plan.put("WheelCornerModule150", lower, y, z, paint, pose)
