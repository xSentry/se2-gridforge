import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from gridforge import Plan
from gridforge.catalog import checked
from gridforge.npc import simulate


def actor(name, start, end):
    return {
        "id": name,
        "size": [1, 4, 1],
        "home": [start, 0, 0],
        "stops": [{"at": [end, 0, 0], "task": "inspect", "wait": 4}],
    }


class Duty(unittest.TestCase):
    def setUp(self):
        catalog = {
            "Cell": {
                "min": [0, 0, 0],
                "size": [1, 1, 1],
                "faces": ["Left", "Right", "Up", "Down"],
                "prefab": "00000000-0000-0000-0000-000000000001",
            }
        }
        self.plan = Plan("Lane", catalog=checked(catalog))
        for x in range(5):
            self.plan.put("Cell", x, -1, 0)
        self.shift = {"ticks": 15, "actors": [actor("A", 0, 2)]}

    def rehearse(self, **changes):
        return simulate([self.plan], {}, {**self.shift, **changes})

    def test_interruption_preserves_remaining_work_and_post(self):
        events = [
            {"tick": 4, "actor": "A", "event": "alarm"},
            {"tick": 7, "actor": "A", "event": "clear"},
        ]
        report = self.rehearse(events=events)
        self.assertTrue(report["ok"])
        self.assertEqual(report, self.rehearse(events=events))
        self.assertEqual(
            [(r["tick"], r["state"], r["task"]) for r in report["actors"]["A"]],
            [
                (0, "walking", "inspect"),
                (2, "work", "inspect"),
                (4, "responding", "respond"),
                (6, "alert", "respond"),
                (7, "walking", "inspect"),
                (9, "work", "inspect"),
                (11, "walking", "post"),
                (13, "work", "post"),
                (14, "walking", "inspect"),
            ],
        )

    def test_blocked_and_unobserved_leg(self):
        self.plan.put("Cell", 1, 0, 0)
        report = self.rehearse()
        self.assertFalse(report["ok"])
        self.assertEqual(report["actors"]["A"][0]["state"], "blocked")
        failures = {(e["task"], e["code"]) for e in report["issues"]}
        self.assertEqual(failures, {("inspect", "headroom"), ("post", "headroom")})

    def test_crossing_and_swap(self):
        for end, tick in [(4, 2), (3, 2)]:
            actors = [actor("A", 0, end), actor("B", end, 0)]
            report = self.rehearse(actors=actors)
            self.assertFalse(report["ok"])
            (issue,) = report["issues"]
            self.assertEqual((issue["code"], issue["tick"]), ("traffic", tick))

    def test_casualty_removes_traffic_and_cannot_resume(self):
        actors = [actor("A", 0, 4), actor("B", 4, 0)]
        events = [{"actor": "A", "tick": 1, "event": "casualty"}]
        report = self.rehearse(
            actors=actors,
            events=events,
            expect=[
                {"actor": "A", "tick": 0, "state": "walking"},
                {
                    "actor": "A",
                    "tick": 15,
                    "state": "inactive",
                    "task": None,
                    "at": [1, 0, 0],
                },
            ],
        )
        self.assertTrue(report["ok"])
        with self.assertRaises(ValueError):
            self.rehearse(events=events + [{"actor": "A", "tick": 2, "event": "alarm"}])

    def test_reject_invalid_events_and_references(self):
        for change in (
            {"events": [{"actor": "A", "tick": -1, "event": "alarm"}]},
            {"events": [{"actor": "A", "tick": 0, "event": "clear"}]},
            {"events": [{"actor": "B", "tick": 0, "event": "alarm"}]},
            {"events": [{"actor": [], "tick": 0, "event": "alarm"}]},
            {"events": None},
            {"expect": [{"actor": "B", "tick": 0, "state": "walking"}]},
            {"ticks": True},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.rehearse(**change)

    def test_expectation_reports_actual_sample_between_transitions(self):
        report = self.rehearse(expect=[{"actor": "A", "tick": 1, "state": "work"}])
        self.assertFalse(report["ok"])
        (issue,) = report["issues"]
        self.assertEqual(issue["code"], "expectation")
        self.assertEqual(issue["actual"]["at"], [1, 0, 0])

    def test_replay_is_data_and_preserves_existing_files(self):
        with TemporaryDirectory() as directory:
            page = Path(directory) / "preview.html"
            self.shift["actors"][0]["id"] = "</script><script>unexpected()"
            report = simulate([self.plan], {}, self.shift, replay=page)
            self.assertEqual(report["replay"], str(page))
            text = page.read_text(encoding="utf-8")
            self.assertNotIn("<script>unexpected()", text)
            self.assertIn('id="time"', text)
            with self.assertRaises(FileExistsError):
                simulate([self.plan], {}, self.shift, replay=page)
            self.assertEqual(page.read_text(encoding="utf-8"), text)
