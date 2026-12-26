import unittest

from gridforge import POSE, Plan, PlanError
from gridforge.catalog import checked
from gridforge.mounts import contacts, disconnected
from gridforge.project import diff, document, parse


def test_data():
    return {
        "Unit": {
            "min": [0, 0, 0],
            "size": [2, 2, 2],
            "faces": ["Right", "Left"],
            "prefab": "00000000-0000-0000-0000-000000000001",
            "mounts": {"Right": [[1, 0, 0]], "Left": [[0, 0, 0]]},
        }
    }


class Interchange(unittest.TestCase):
    def test_schema(self):
        from gridforge.schema import schema

        block = schema()["$defs"]["block"]
        self.assertEqual(set(block["properties"]["pose"]["enum"]), set(POSE))
        self.assertEqual(block["required"], ["kind", "x", "y", "z"])

    def test_roundtrip(self):
        cat = checked(test_data())
        self.assertEqual(len(POSE), 24)
        self.assertEqual(len({entry[:2] for entry in POSE.values()}), 24)
        p = Plan("Base", catalog=cat)
        for i, k in enumerate(POSE):
            p.put("Unit", 2 * i, -5, 2, "Amber", k, progress=0.5)
        q = Plan("Mobile", catalog=cat, dynamic=True)
        q.put("Unit", -5, 1, 2)
        data = document("Group", [p, q])
        name, plans, checks = parse(data, cat)
        self.assertEqual(data, document(name, plans, checks))
        self.assertEqual(p.source(), plans[0].source())
        self.assertTrue(plans[1].dynamic)
        with self.assertRaises(ValueError):
            parse({**data, "schema": 2}, cat)

    def test_mount_overlap(self):
        for pose, y, status in (
            ("N", 0, "confirmed"),
            ("N", 1, "blocked"),
            ("E", 0, "blocked"),
            ("S", 0, "blocked"),
            ("S", -1, "blocked"),
        ):
            p = Plan("Patch", catalog=checked(test_data()))
            p.put("Unit", 0, 0, 0)
            p.put("Unit", 2, y, 0, pose=pose)
            self.assertEqual(contacts(p), [(0, 1, status)])
            self.assertEqual(disconnected(p), {1} if status == "blocked" else set())
        p = Plan("Rotate", catalog=checked(test_data()))
        p.put("Unit", 0, 0, 0, pose="E")
        p.put("Unit", 0, 0, 2, pose="E")
        self.assertEqual(contacts(p), [(0, 1, "confirmed")])
        p.progress[1] = 0.5
        self.assertEqual(contacts(p), [(0, 1, "possible")])

    def test_catalogue(self):
        original = test_data()
        modified = test_data()
        modified["Unit"].pop("mounts")
        modified["Unit"]["min"][0] = -2
        modified["New"] = modified.pop("Unit").copy()
        delta = diff(checked(original), checked(modified))
        self.assertEqual((delta["added"], delta["removed"]), (["New"], ["Unit"]))
        modified["Unit"] = modified.pop("New")
        self.assertEqual(
            set(diff(checked(original), checked(modified))["changed"]["Unit"]),
            {"min", "mounts"},
        )
        original["Unit"]["mounts"]["Right"] = [[3, 0, 0]]
        with self.assertRaises(ValueError):
            checked(original)

    def test_collision_ids(self):
        cat = checked(test_data())
        row = {"kind": "Unit", "x": 0, "y": 0, "z": 0}
        data = {"name": "Test", "blocks": [row, row, {**row, "x": 2}]}
        with self.assertRaises(PlanError):
            parse(data, cat)
        _, plans, _ = parse(data, cat, allow_overlap=True)
        self.assertEqual(plans[1].source_offset, 1)
        self.assertEqual(plans[1].source_root, "Test")
        self.assertEqual([len(p.parts) for p in plans], [1, 2])
