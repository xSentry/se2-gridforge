"""Screen sloped windows for visible gaps at same-grid box contacts."""

from itertools import combinations

from .mounts import surface_pairs
from .rotation import BY_DIRECTION

TOLERANCE_M = 0.05


class Glazing:
    def __init__(self, plans):
        self.pairs = []
        self.selected = {p.name: set() for p in plans}
        self.bounds = {}
        for plan in plans:
            slopes = {
                i
                for i, part in enumerate(plan.parts)
                if part.kind.startswith("WindowSlope")
            }
            if not slopes:
                continue
            for i, j, axis in surface_pairs(plan):
                if i in slopes or j in slopes:
                    if i not in slopes:
                        i, j = j, i
                    # A sign brushing one corner of the box need not join the
                    # pane. Still report these partial overlaps for review.
                    pane, other = plan.parts[i], plan.parts[j]
                    spans_edge = any(
                        other.lower[k] <= pane.lower[k]
                        and pane.lower[k] + pane.size[k]
                        <= other.lower[k] + other.size[k]
                        for k in range(3)
                        if k != axis
                    )
                    self.pairs.append((plan, i, j, spans_edge))
                    self.selected[plan.name].update((i, j))

    def add(self, copies, meshes, rotation, offset):
        """Project every component of each posed model before GPU upload."""
        import numpy as np

        targets = [(p, i, part) for p, i, part in copies if i in self.selected[p.name]]
        if not targets:
            return

        # Test axis-aligned gaps and both hands of 1:1 and 2:1 slopes.
        basis = np.eye(3)
        directions = np.array(
            [
                *basis,
                *(
                    a + k * b
                    for a, b in combinations(basis, 2)
                    for k in (-2, -1, -0.5, 0.5, 1, 2)
                ),
            ]
        )
        directions /= np.linalg.norm(directions, axis=1)[:, None]
        vertices = np.vstack([v[:, :3] for _, v, _ in meshes]) @ rotation.T + offset
        by_pose = {}
        for plan, index, part in targets:
            axes = BY_DIRECTION[part.forward, part.up]
            if axes not in by_pose:
                posed = vertices[:, [abs(d) - 1 for d in axes]] * np.sign(axes)
                projected = posed @ directions.T
                by_pose[axes] = projected.min(0), projected.max(0)
            lo, hi = by_pose[axes]
            shift = directions @ part.pivot * 0.25
            key = plan.name, index
            low, high = lo + shift, hi + shift
            if key in self.bounds:
                old_low, old_high = self.bounds[key]
                low, high = np.minimum(low, old_low), np.maximum(high, old_high)
            self.bounds[key] = low, high

    def report(self):
        issues = []
        partial = []
        for plan, i, j, spans_edge in self.pairs:
            a, b = self.bounds[plan.name, i]
            c, d = self.bounds[plan.name, j]
            gap = float(max((a - d).max(), (c - b).max()))
            if gap > TOLERANCE_M:
                findings = issues if spans_edge else partial
                findings.append(
                    {
                        "code": "glazing_gap",
                        "root": plan.name,
                        "index": i,
                        "other_index": j,
                        "at": plan.parts[i].lower,
                        "existing_cell": plan.parts[j].lower,
                        "gap_lower_bound_m": round(gap, 4),
                        "message": "Sloped window mesh misses its neighbour. Check pane orientation and frame.",
                    }
                )
        return {
            "pairs": len(self.pairs),
            "tolerance_m": TOLERANCE_M,
            "issues": issues,
            "partial_contacts": partial,
            "ok": not issues,
        }
