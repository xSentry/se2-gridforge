"""Wheel placement from the original 10-cell-wide chassis."""


def axle(plan, x, y, z, paint="Coal"):
    """x is the chassis centre line. z is the lower edge of the wheel modules."""
    if not plan.dynamic:
        raise ValueError("An axle needs a dynamic plan")
    plan.put("WheelCornerModule150", x + 5, y, z, paint, "S")
    plan.put("WheelCornerModule150", x - 6, y, z, paint)
