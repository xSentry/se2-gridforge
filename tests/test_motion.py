"""Motion, swept bounds and reaction fixtures independent of game data."""

import math
import unittest
from importlib.util import find_spec
from types import SimpleNamespace

from gridforge._joints import IDENTITY, overlap
from gridforge._loads import load_case, reactions
from gridforge._sweep import shaft, sweep
from gridforge.motion import Joint, Mechanism, anchors, schedule, simulate, value


def part(x, y, z=0, up="Up"):
    return SimpleNamespace(
        pivot=(x, y, z), lower=(x, y, z), size=(1, 1, 1), forward="Forward", up=up
    )


def joint(i=0, kind="piston"):
    if kind == "piston":
        start = {"extension": 0}
        limits = {"extension": (0, 4)}
    else:
        start = {"angle": 0, "vertical_offset": 0}
        limits = {"angle": (-360, 360), "vertical_offset": (0, 0.1)}
    return Joint((0, i), (1, i), kind, start, limits, (-2, 2), 500, 2000)


def rig(rotary=False, paired=False):
    joints = [joint(kind="rotor" if rotary else "piston")]
    parts = {(0, 0): part(0, 0), (1, 0): part(0, 0)}
    if paired:
        joints.append(joint(1))
        parts[0, 1] = part(4, 0)
        parts[1, 1] = part(4, 0)
    return Mechanism(
        parts, joints, {i: ((0, 0, 0), IDENTITY) for i in range(2)}, {0}, {}
    )


class SweepTests(unittest.TestCase):
    def test_linear_tunneling_and_shaft(self):
        m = rig()
        m.parts[0, 2] = part(2, 7)
        m.parts[1, 3] = part(2, 0)
        m.parts[0, 4] = part(0, 4)
        m.curves[(0, 0), "extension"] = (0, 1, [0, 3])
        a, b = m.pose(0), m.pose(1)
        for f in (a, b):
            self.assertFalse(overlap(f.shapes[0, 2], f.shapes[1, 3]))
        events = sweep(a, b, m.pose, m.excluded)
        event = next(e for e in events if e[0] == ((0, 2), (1, 3)))
        self.assertAlmostEqual(event[2], 5 / 12)
        self.assertAlmostEqual(event[3], 7 / 12)
        self.assertTrue(any((0, 0, "shaft") in e[0] for e in events))
        self.assertEqual(shaft(part(3, 0, up="Left"), 2).lower, [1, 0, 0])

    def test_rotation_mid_arc_and_inconclusive_budget(self):
        m = rig(rotary=True)
        m.parts[1, 3] = part(6, 0)
        m.parts[0, 4] = part(1, 0, 6)
        m.curves[(0, 0), "angle"] = (0, 1, [0, 180])
        a, b = m.pose(0), m.pose(1)
        for f in (a, b):
            self.assertFalse(overlap(f.shapes[0, 4], f.shapes[1, 3]))
        self.assertTrue(
            any(e[1] == "unresolved" for e in sweep(a, b, m.pose, m.excluded, depth=0))
        )
        self.assertTrue(
            any(e[1] == "collision" for e in sweep(a, b, m.pose, m.excluded))
        )

    def test_rotating_plane_contact(self):
        m = rig(rotary=True)
        m.parts[1, 1] = part(1, 1)
        m.curves[(0, 0), "angle"] = (0, 1, [0, 130])
        self.assertEqual(sweep(m.pose(0), m.pose(1), m.pose, m.excluded), [])

    def test_synchronized_then_mismatched(self):
        m = rig(paired=True)
        for j in m.joints:
            m.curves[j.key, "extension"] = (0, 1, [0, 1, 0])
        frames, hits, conflict, _ = simulate(m, [0, 0.5, 1, 2], None)
        self.assertEqual(frames[1]["grids"][1]["p"], [0, 0.75, 0])
        self.assertFalse(hits or conflict)
        m.curves[(0, 1), "extension"] = (0, 1, [0, 0.9, 0])
        frames, _, conflict, _ = simulate(m, [0, 0.5, 1, 2], None)
        self.assertEqual(len(frames), 1)
        self.assertEqual(conflict["seconds"], 0.5)
        self.assertIn("50 mm", conflict["reason"])

    def test_key_times_speed_and_limits(self):
        t = dict(base=[0, 0], angle="full", start=1, end=2)
        data = dict(seconds=4, steps=1, tracks=[t])
        times, curves, warnings = schedule([joint(kind="rotor")], data)
        self.assertIn(1, times)
        self.assertIn(2, times)
        self.assertAlmostEqual(warnings[0]["requested"], math.tau)
        c = curves[(0, 0), "angle"]
        self.assertEqual([value(c, v) for v in (0, 1.5, 4)], [0, 180, 360])
        for bad in (
            [t, t],
            [dict(t, angle=[0, 400])],
            [dict(t, angle=[True, 0])],
            [dict(t, base=[0, False])],
        ):
            with self.assertRaises(ValueError):
                schedule([joint(kind="rotor")], dict(data, tracks=bad))

    def test_floating_component_anchor(self):
        m = rig()
        self.assertEqual(
            anchors({0: None, 1: None, 2: None}, m.joints, set(), []), {0, 2}
        )


@unittest.skipUnless(find_spec("numpy"), "optional load solver")
class Loads(unittest.TestCase):
    def loads(self, m, center):
        return load_case(
            dict(
                loads=[dict(grid=1, mass_kg=100, center_m=[center, 0.125, 0.125])],
                gravity_m_s2=[0, -10, 0],
                supports="pinned",
            ),
            m.frames,
            m.fixed,
        )

    def test_equal_split_then_off_center_overload(self):
        m = rig(paired=True)
        for x, expected in ((0.625, [500, 500]), (0.375, [750, 250])):
            answer = reactions(m.pose(0), m.joints, self.loads(m, x))
            self.assertTrue(answer["balanced"])
            for r, f in zip(answer["reactions"], expected):
                self.assertAlmostEqual(r["effort"], f)
                self.assertAlmostEqual(r["shares"][0]["fraction"], f / 1000)
                self.assertEqual(r["overload"], f > 500)

    def test_moment_required(self):
        m = rig()
        case = self.loads(m, 1.125)
        self.assertFalse(reactions(m.pose(0), m.joints, case)["balanced"])
        result = reactions(m.pose(0), m.joints, (*case[:2], "rigid"))
        self.assertAlmostEqual(result["reactions"][0]["moment_nm"][2], 1000)

    def test_missing_grid_mass(self):
        with self.assertRaisesRegex(ValueError, "every free grid"):
            load_case(
                dict(loads=[dict(grid=1, mass_kg=1, center_m=[0, 0, 0])]),
                {0, 1, 2},
                {0},
            )

    def test_inverted_support_pivot(self):
        m = rig(paired=True)
        for key in [(0, 1), (1, 1)]:
            m.parts[key].up = "Down"
            m.parts[key].pivot = (5, 1, 0)
        # Second support is inverted, so shift its base pivot up by twice
        # the piston resting distance to keep the two constraints compatible.
        m.parts[0, 1].pivot = (5, 3, 0)
        answer = reactions(m.pose(0), m.joints, self.loads(m, 0.625))
        self.assertTrue(answer["balanced"])
        for row in answer["reactions"]:
            self.assertAlmostEqual(row["shares"][0]["fraction"], 0.5)
