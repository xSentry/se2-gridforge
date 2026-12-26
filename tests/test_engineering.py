import json
import unittest

from gridforge import Plan
from gridforge.catalog import DIRECTIONS, checked
from gridforge.engineering import analyze


def fixture():
    sizes = {
        "Tile": [5, 1, 7],
        "Gate": [5, 5, 1],
        "Cell": [1, 1, 1],
        "Patch": [1, 1, 1],
        "Beam": [5, 1, 1],
    }
    rows = {
        kind: {
            "prefab": f"00000000-0000-0000-0000-{i + 1:012}",
            "min": [0, 0, 0],
            "size": size,
            "faces": sorted(DIRECTIONS),
        }
        for i, (kind, size) in enumerate(sizes.items())
    }
    rows["Patch"]["mounts"] = {face: [[0, 0, 0]] for face in DIRECTIONS}
    return checked(rows)


class Engineering(unittest.TestCase):
    def setUp(self):
        self.catalog = fixture()
        self.plan = Plan("Base", catalog=self.catalog)
        self.plan.put("Tile", 0, -1, 0)
        self.route = {
            "name": "entry",
            "points": [[1, 0, 0], [1, 0, 4]],
            "size": [3, 4, 3],
        }

    def test_gate(self):
        self.plan.put("Gate", 0, 0, 3)
        aperture = {
            "root": "Base",
            "index": 1,
            "lower": [1, 0, 3],
            "size": [3, 4, 1],
            "open": True,
        }
        checks = {"routes": [self.route], "doors": [aperture]}
        result = analyze([self.plan], checks)
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["routes"][0]["path"]), 5)
        self.assertEqual(json.dumps(result), json.dumps(analyze([self.plan], checks)))
        for change in ({"open": False}, {"size": [2, 4, 1]}, {"size": [3, 3, 1]}):
            failed = analyze([self.plan], {**checks, "doors": [{**aperture, **change}]})
            self.assertFalse(failed["ok"])
            self.assertEqual(failed["issues"][0]["kind"], "Gate")
        self.assertIn((2, 0, 3), self.plan.cells)

    def test_detour_and_lip(self):
        self.plan.put("Cell", 2, 0, 3)
        route = {
            **self.route,
            "points": [[2, 0, 0], [2, 0, 6], [2, 0, 0]],
            "size": [1, 4, 1],
        }
        path = analyze([self.plan], {"routes": [route]})["routes"][0]["path"]
        self.assertNotIn((2, 0, 3), path)
        self.assertEqual(len(path), 17)
        self.assertFalse(analyze([self.plan], {"routes": [self.route]})["ok"])
        self.plan.put("Beam", 0, 0, 4)
        self.assertFalse(analyze([self.plan], {"routes": [route]})["ok"])
        route["step"] = 1
        self.assertTrue(analyze([self.plan], {"routes": [route]})["ok"])
        self.plan.put("Cell", 4, 1, 4)
        self.plan.put("Cell", 4, 2, 4)
        self.plan.put("Cell", 4, 3, 4)
        self.plan.put("Cell", 4, 4, 4)
        self.plan.put("Beam", 0, 4, 5)
        self.assertEqual(
            analyze([self.plan], {"routes": [route]})["issues"][0]["code"], "headroom"
        )

    def test_missing_support(self):
        for change in ({"support": ["Gate"]}, {"points": [[-1, 0, 0], [1, 0, 4]]}):
            report = analyze([self.plan], {"routes": [{**self.route, **change}]})
            self.assertEqual(report["issues"][0]["code"], "support")

    def test_service(self):
        row = {
            "name": "panel",
            "lower": [0, 0, 0],
            "size": [1, 2, 1],
            "eye": [0, 1, 0],
            "target": [0, 1, 4],
            "reach": 4,
        }

        def service(**kwargs):
            return analyze([self.plan], {"clearance": [{**row, **kwargs}]})["issues"]

        self.assertEqual(service()[0]["code"], "missing_target")
        self.plan.put("Gate", 0, 0, 4)
        self.assertFalse(service())
        self.assertEqual(service(reach=3)[0]["code"], "reach")
        self.plan.put("Cell", 0, 0, 1)
        self.assertFalse(service())
        self.plan.put("Cell", 0, 1, 1)
        self.assertEqual(service()[0]["code"], "sight")
        self.assertEqual(service(size=[1, 2, 2])[0]["code"], "clearance")

    def test_continuous_sweep(self):
        rover = Plan("Cart", dynamic=True, catalog=self.catalog)
        rover.put("Cell", 0, 0, 0)
        self.plan.put("Cell", 2, 0, 2)
        row = {
            "name": "drive",
            "root": "Cart",
            "points": [[0, 0, 0], [4, 0, 4]],
            "size": [1, 1, 1],
        }

        def sweep(points):
            return analyze([self.plan, rover], {"sweeps": [{**row, "points": points}]})[
                "issues"
            ]

        hit = sweep(row["points"])[0]
        self.assertEqual(hit["at"], [2, 0, 2])
        self.assertEqual(hit["fraction"], 0.25)
        self.assertEqual(hit["root"], "Base")
        self.assertFalse(sweep([[0, 0, 0], [1, 0, 4], [4, 0, 4]]))
        self.assertEqual(sweep([[1, 0, 0], [4, 0, 4]])[0]["code"], "envelope")

    def test_power_never_leaks(self):
        spare = Plan("Spare", catalog=self.catalog)
        spare.put("Cell", 9, 0, 0)
        self.plan.put("Cell", 2, 0, 0)
        devices = [
            {"root": "Base", "index": 0, "supply": 2},
            {"root": "Base", "index": 1, "load": 2},
            {"root": "Spare", "index": 0, "supply": 100},
        ]
        self.assertTrue(analyze([self.plan, spare], {"power": devices})["ok"])
        devices[0]["enabled"] = False
        report = analyze([self.plan, spare], {"power": devices})
        self.assertEqual(report["power"]["Base"]["reserve"], -2)
        self.assertEqual(report["issues"][0]["loads"], [1])

    def test_fractional_ratings(self):
        for x in range(2):
            self.plan.put("Cell", x, 0, 0)
        checks = {
            "power": [
                {"root": "Base", "index": 0, "supply": 0.3},
                {"root": "Base", "index": 1, "load": 0.1},
                {"root": "Base", "index": 2, "load": 0.2},
            ]
        }
        report = analyze([self.plan], checks)
        self.assertTrue(report["ok"])
        self.assertEqual(report["power"]["Base"]["reserve"], 0)
        json.dumps(report, allow_nan=False)

    def test_damage(self):
        checks = {
            "power": [
                {"root": "Bar", "index": 0, "supply": 10},
                {"root": "Bar", "index": 2, "load": 8},
            ],
            "damage": [{"root": "Bar", "remove": [1]}],
        }
        for kind in ("Patch", "Cell"):
            plan = Plan("Bar", catalog=self.catalog)
            for x in range(3):
                plan.put(kind, x, 0, 0)
            report = analyze([plan], checks)
            self.assertEqual([i["code"] for i in report["issues"]], ["split", "power"])
            self.assertEqual(report["damage"][0]["components"], [[0], [2]])
            for x in range(3):
                plan.put(kind, x, 1, 0)
            report = analyze([plan], checks)
            self.assertTrue(report["ok"])
            self.assertEqual(report["damage"][0]["uncertain"], kind == "Cell")

    def test_invalid_inputs(self):
        for checks in (
            {"path": []},
            {"power": [{"root": "Base", "index": 0, "load": -2}]},
            {"damage": [{"root": "Base", "remove": [4]}]},
            {"routes": [{**self.route, "step": True}]},
            {"sweeps": [{**self.route, "root": "Base"}]},
            {
                "doors": [
                    {
                        "root": "Base",
                        "index": 0,
                        "lower": [0, 0, 0],
                        "size": [1, 2, 3],
                        "open": True,
                    }
                ]
            },
        ):
            with self.assertRaises(ValueError):
                analyze([self.plan], checks)
