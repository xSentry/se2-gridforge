import json
import unittest
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from gridforge import CUBE, DOOR, FLOOR, POSE, Plan, PlanError, export, validate_roots
from gridforge.patterns import foundation
from gridforge.vehicle import axle


def block(n, size, minimum=(0, 0, 0)):
    return {
        "prefab": f"00000000-0000-0000-0000-{n:012}",
        "min": minimum,
        "size": size,
        "faces": [],
    }


class Geometry(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.catalog = self.root / "fixture.json"
        self.catalog.write_text(
            json.dumps(
                {
                    CUBE: block(1, [2] * 3),
                    DOOR: block(2, [3, 4, 5], [-2, 1, -1]),
                    FLOOR: block(3, [10, 1, 10]),
                    "ArmorSlab50Light": block(4, [10, 10, 2]),
                    "WheelCornerModule150": block(5, [1, 4, 2]),
                }
            )
        )

    def plan(self, name="Probe", **kw):
        return Plan(name, catalog=self.catalog, **kw)

    def test_input(self):
        p = self.plan()
        with self.assertRaises(PlanError):
            p.validate()
        for options in [
            {"pose": "Z"},
            {"progress": True},
            {"progress": 0},
            {"paint": "Blue"},
            {"progress": float("nan")},
        ]:
            with self.assertRaises(PlanError):
                p.put(CUBE, 0, 0, 0, **options)
        for x in [True, 0.5, 2**31]:
            with self.assertRaises(PlanError):
                p.put(CUBE, x, 0, 0)
        self.assertFalse(p.cells)
        with self.assertRaises(ValueError):
            p.deck(0, 0, 0, 0, 1)

    def test_foundation(self):
        p = self.plan()
        p.deck(-10, -1, 0, 2, 2)
        foundation(p)
        p.validate()
        self.assertEqual(len(p.cells), 1200)
        self.assertIn((9, -3, 19), p.cells)

    def test_axle(self):
        p = self.plan(dynamic=True)
        for x in range(-5, 5, 2):
            p.put(CUBE, x, -1, 0)
        axle(p, 0, -1, 0)
        p.validate()
        self.assertEqual(
            [part.forward for part in p.parts[-2:]], ["Backward", "Forward"]
        )

    def test_roots(self):
        a = self.plan("Base")
        a.put(CUBE, 0, 0, 0)
        for x in (1, 2, 3):
            b = self.plan("Cart", dynamic=True)
            b.put(CUBE, x, 0, 0)
            if x < 3:
                with self.assertRaises(PlanError):
                    validate_roots([a, b], isolated=True)
            if x == 1:
                with self.assertRaises(PlanError) as err:
                    export("Pair", [a, b], self.root)
                self.assertEqual(err.exception.detail["existing_root"], a.name)
                self.assertEqual(err.exception.detail["root"], b.name)
                self.assertEqual(err.exception.detail["index"], 0)
            else:
                code = export("Pair", [a, b], self.root).read_text()
                self.assertIn("up, true)", code)
                self.assertIn("up, false)", code)
                self.assertIn("g0.Spawn(), g1.Spawn()", code)

    def test_generation(self):
        p = self.plan()
        p.put(CUBE, 0, 0, 0)
        p.put(CUBE, 2, 0, 0, "Amber", progress=0.43)
        outputs = []
        for d in ["one", "nested/two"]:
            path = p.export(self.root / d, namespace="Acme.Mod")
            self.assertIn("namespace Acme.Mod;", (path.parent / "Forge.cs").read_text())
            outputs.append(path.read_bytes())
        self.assertEqual(outputs[0], outputs[1])
        self.assertIn(b"Amber, 0.43f", outputs[0])
        self.assertEqual(p.source(start=1).count('Block("'), 1)
        for ns in ["class", "A.B;", "A..B", ""]:
            with self.assertRaises(ValueError):
                p.source(namespace=ns)
        with self.assertRaises(ValueError):
            p.export(path.parent)
        p.name = "../escape"
        with self.assertRaises(ValueError):
            p.export(self.root)

    def test_orientation(self):
        # Reconstruct each world axis independently from SE2 forward and up.
        vectors = {
            "Forward": (0, 0, -1),
            "Backward": (0, 0, 1),
            "Up": (0, 1, 0),
            "Down": (0, -1, 0),
            "Right": (1, 0, 0),
            "Left": (-1, 0, 0),
        }
        for key, (f, u, _) in POSE.items():
            a, b = vectors[f], vectors[u]
            r = tuple(a[i - 2] * b[i - 1] - a[i - 1] * b[i - 2] for i in range(3))
            plan = self.plan()
            plan.put(DOOR, -9, 2, 13, pose=key)
            pivot = plan.parts[0][1]
            bounds = plan.catalog[DOOR]
            corners = product(
                *[(x, x + n - 1) for x, n in zip(bounds["min"], bounds["size"])]
            )
            for x, y, z in corners:
                self.assertIn(
                    tuple(pivot[i] + r[i] * x + b[i] * y - a[i] * z for i in range(3)),
                    plan.cells,
                    key,
                )

    def test_existing_method_requires_identical_rows(self):
        from gridforge.export import matches_method, method

        plan = self.plan()
        plan.put(CUBE, 0, 0, 0)
        existing = method(plan)
        self.assertTrue(matches_method(plan, existing))
        self.assertFalse(matches_method(plan, existing.replace("Coal", "Red")))
        plan.put(CUBE, 2, 0, 0)
        self.assertFalse(matches_method(plan, existing))

    def test_bad_placements(self):
        p = self.plan()
        p.put(CUBE, 0, 0, 0)
        with self.assertRaises(ValueError):
            p.put(CUBE, 1, 1, 1)
        with self.assertRaises(ValueError):
            p.put(CUBE, 0, 0, 0, progress=0.5)
        with self.assertRaises(ValueError):
            p.put(CUBE, 2, 2, 2, progress=1.1)
        p.put(CUBE, 2, 2, 2)
        self.assertFalse(p.progress)
        with self.assertRaisesRegex(ValueError, "isolated"):
            p.validate()


if __name__ == "__main__":
    unittest.main()
