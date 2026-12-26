"""Synthetic boxes with the interfaces required by the component functions."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import UUID

from gridforge import CUBE, DOOR, FLOOR, LIGHT, WALL, Plan, PlanError
from gridforge.components import chassis, industrial, service_core
from gridforge.engineering import analyze
from gridforge.patterns import GLASS, RAIL


def fixture():
    # Deliberately use zero-based synthetic pivots. These rows cannot spawn.
    shapes = {
        (10, 1, 10): [FLOOR],
        (10, 10, 1): [WALL, GLASS],
        (10, 10, 2): [DOOR],
        (10, 10, 20): ["Stairs500"],
        (1, 4, 10): [RAIL],
        (2, 1, 1): [LIGHT],
        (1, 1, 1): ["ControlPanel25"],
        (6, 5, 1): ["LCDWide150"],
        (2, 2, 2): [CUBE, "Spotlight50", "Gyroscope50"],
        (6, 4, 6): ["Battery150"],
        (6, 6, 6): ["CargoContainer150", "Cockpit150"],
        (1, 4, 2): ["WheelCornerModule150"],
    }
    result = {}
    for size, kinds in shapes.items():
        for key in kinds:
            result[key] = {
                "min": [0, 0, 0],
                "size": size,
                "faces": [],
                "prefab": str(UUID(int=len(result) + 1)),
            }
    return result


class Components(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.catalog = Path(work.name) / "synthetic.json"
        rows = fixture()
        vanilla = self.catalog.parent / "GameData/Vanilla"
        (vanilla / "Assets/Blocks").mkdir(parents=True)
        folder = vanilla / "Content/Blocks"
        folder.mkdir(parents=True)
        for k in ("CargoContainer150", "Cockpit150"):
            rows[k]["source"] = f"Blocks/{k}_Server.def"
            markers = []
            for sign in (-1, 1):
                position = {"X": 0.625, "Y": 0.625, "Z": 0.625 + sign * 0.75}
                orientation = {
                    "X": 0,
                    "Y": int(sign == 1),
                    "Z": 0,
                    "W": int(sign == -1),
                }
                markers.append(
                    {
                        "Name": f"Conveyor{sign}",
                        "Scale": {"X": 1.5, "Y": 1.5, "Z": 0.1},
                        "Transform": {
                            "Transform": {
                                "Position": position,
                                "Orientation": orientation,
                            }
                        },
                    }
                )
            for suffix, data in (
                ("Server", {"Guid": rows[k]["prefab"]}),
                ("BlockModelDefinition", {"Model": "fixture", "Dummies": markers}),
            ):
                (folder / f"{k}_{suffix}.def").write_text(json.dumps({"$Value": data}))
        self.catalog.write_text(json.dumps(rows), encoding="utf-8")
        env = patch.dict("os.environ", GRIDFORGE_SDK=str(self.catalog.parent))
        env.start()
        self.addCleanup(env.stop)

    def design(self, **options):
        return industrial("Plant", catalog=self.catalog, **options)

    def test_lamps_above_windows_have_ceiling_support(self):
        for seed in range(4):
            site = self.design(seed=seed)[0][0]
            lamps = [
                part for part in site.parts if part.kind == LIGHT and part.lower[2] == 0
            ]
            self.assertEqual(len(lamps), 4)
            for lamp in lamps:
                x, y, z = lamp.lower
                wall = site.parts[site.cells[x, y, z - 1]]
                if wall.kind == GLASS:
                    self.assertEqual(lamp.forward, "Down")
                    self.assertEqual(site.parts[site.cells[x, y + 1, z]].kind, FLOOR)
                else:
                    self.assertEqual(wall.kind, DOOR)
                    self.assertEqual(lamp.forward, "Backward")

    def test_builder_target(self):
        from gridforge import export

        plans = self.design(seed=23)[0]
        output = self.catalog.parent / "builder"
        code = export("Plant", plans, output, target="builder").read_text()
        self.assertIn("Fill_Plant", code)
        self.assertIn("roots[1]", code)
        self.assertNotIn("Spawn_Plant", code)
        self.assertNotIn("BuildOne", (output / "Forge.cs").read_text())
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            export("Plant", plans, output)
        plans[0].progress[1] = 0.4
        with self.assertRaisesRegex(ValueError, "complete blocks"):
            export("Plant", plans, output, target="builder")

    def test_seed_determinism(self):
        def generate(seed):
            plans, checks = self.design(seed=seed)
            return ([p.source() for p in plans], json.dumps(checks))

        first = generate(4)
        self.assertEqual(first, generate(4))
        self.assertNotEqual(first, generate(5))

    def test_paths_and_rollout(self):
        for axles in (0, 2, 3):
            with self.subTest(axles=axles):
                plans, checks = self.design(axles=axles, seed=axles, bays=3, pad=3)
                result = analyze(plans, checks)
                self.assertTrue(result["ok"], result["issues"])
                self.assertEqual(len(plans), 2 if axles else 1)
                self.assertEqual(len(result["routes"]), 3 if axles else 2)
                if axles:
                    wheels = [
                        p for p in plans[1].parts if p.kind == "WheelCornerModule150"
                    ]
                    self.assertEqual(len(wheels), 2 * axles)
                    self.assertTrue(plans[1].dynamic)
                else:
                    self.assertNotIn("sweeps", checks)

    def test_blocked_approach_and_lane(self):
        plans, checks = self.design()
        for door in checks["doors"]:
            door["open"] = False
        # The obstacle is along the roll-out lane and clear of the parked chassis.
        plans[0].put(CUBE, -43, 0, -38)
        result = analyze(plans, checks)
        self.assertEqual(
            {row["check"] for row in result["issues"]}, {"routes", "sweeps"}
        )

    def test_declared_power_is_local(self):
        plans, checks = self.design(
            ratings={"Battery150": {"supply": 10}, "Spotlight50": {"load": 7}}
        )
        result = analyze(plans, checks)
        self.assertFalse(result["ok"])
        self.assertEqual([row["root"] for row in result["issues"]], ["PlantRover"])

    def test_offsets_and_mirror(self):
        plan = Plan("Upper", catalog=self.catalog)
        plan.deck(-50, 9, 10, 5, 5)
        checks = service_core(plan, -40, 10, 20, bays=3, mirrored=True)
        self.assertTrue(analyze([plan], checks)["ok"])
        panel = checks["clearance"][0]["target"]
        self.assertEqual(panel, [-11, 15, 29])
        self.assertEqual(plan.parts[plan.cells[tuple(panel)]].forward, "Left")

    def test_excessive_rating(self):
        with self.assertRaisesRegex(ValueError, "Invalid rating"):
            self.design(ratings={"Battery150": {"supply": 10**401}})

    def test_constraints(self):
        for bad in [{"bays": 2}, {"depth": True}, {"pad": 1}, {"axles": 4}]:
            with self.assertRaises(PlanError) as error:
                self.design(**bad)
            self.assertEqual(error.exception.detail["code"], "constraint")
            self.assertIn("at", error.exception.detail)
        p = Plan("Station", catalog=self.catalog)
        with self.assertRaises(PlanError):
            chassis(p, 0, 0, 0)
        self.assertEqual(p.parts, [])
