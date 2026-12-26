"""Exercise SDK-driven flight and driving with one-cell fictional machines."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from gridforge import Plan
from gridforge.mobility import assess
from gridforge.rotation import DIRECTION


class Mobility(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.blocks = self.base / "GameData/Vanilla/Content/Blocks"
        self.blocks.mkdir(parents=True)
        (self.base / "GameData/Vanilla/Assets/Blocks").mkdir(parents=True)
        rows = {}
        for i, k in enumerate(
            ("Pilot", "Cell", "Stabilizer", "Jet", "Tyre", "Brick"), 1
        ):
            guid = f"00000000-0000-0000-0000-{i:012}"
            self.definition(k + "_Server", Guid=guid)
            rows[k] = {
                "prefab": guid,
                "source": "Blocks/" + k + "_Server.def",
                "size": [1] * 3,
                "min": [0] * 3,
                "faces": list(DIRECTION),
            }
        self.catalog = self.base / "fixture.json"
        self.catalog.write_text(json.dumps(rows))
        self.definition("Pilot_ControllableSeatComponent")
        self.definition(
            "Cell_Battery_ResourceContainerInventoryDefinition",
            MaxDischargeRate=70,
            MaxCapacity=7000,
        )
        self.definition("Stabilizer_GyroscopeDefinition", MaxTorque=9)
        self.definition(
            "Stabilizer_GyroscopePowerableBlockDefinition ",
            ConsumedResource={"Amount": 3},
        )
        self.definition(
            "Jet_ThrusterDefinition",
            ThrustClass="Ion",
            ThrustPower=100,
            ResourcesRequiredToThrust=10,
        )
        self.definition(
            "Tyre_WheelCornerModuleDefinition",
            MaxTorque=10,
            PropulsionResourceConsumption=5,
            PropulsionController="driver",
        )
        self.definition(
            "Tyre_WheelPropulsionControllerDefinition",
            Guid="driver",
            PropulsionSpeedLimit=15,
        )
        self.plan = Plan("Test", catalog=self.catalog, dynamic=True)
        self.plan.put("Pilot", 0, 0, 0)
        self.plan.put("Cell", 0, 0, 1)
        self.args = {
            "sdk": self.base,
            "mass": 10,
            "speed": 10,
            "stop": 12,
            "gravity": 0,
            "mode": "flight",
            "exhaust": 2,
        }

    def definition(self, name, **values):
        (self.blocks / (name + ".def")).write_text(json.dumps({"$Value": values}))

    def flight(self):
        self.plan.put("Stabilizer", 0, 0, 2)
        for x, y, z, pose in [
            (0, 0, 3, "N"),
            (0, 0, -1, "S"),
            (1, 0, 0, "W"),
            (-1, 0, 0, "E"),
            (0, -1, 0, "U"),
            (0, 1, 0, "D"),
        ]:
            self.plan.put("Jet", x, y, z, pose=pose)

    def drive(self):
        self.args.pop("exhaust")
        self.args.update(mode="drive", gravity=10, radius=0.25, friction=0.5)
        self.plan.put("Brick", 0, 0, 2)
        for z in (0, 2):
            self.plan.put("Tyre", -1, 0, z)
            self.plan.put("Tyre", 1, 0, z, pose="S")

    def assess(self, **changes):
        return assess([self.plan], {}, **{**self.args, **changes})

    def failure(self, code, **changes):
        result = self.assess(**changes)
        self.assertFalse(result["ok"])
        self.assertIn(code, [i["code"] for i in result["issues"]])

    def test_six_directions_energy_and_counterexamples(self):
        self.flight()
        result = self.assess(gravity=5)
        self.assertTrue(result["ok"])
        self.assertEqual(result["power"]["demand"], 63)
        self.assertEqual(result["flight"]["stop_m_by_braking_direction"]["Up"], 10)
        self.assertEqual(result["straight_trip"]["turnaround_m"], 10)
        self.assertEqual(result["straight_trip"]["seconds"], 4)
        self.assertNotIn("driver", json.dumps(result))
        for code, index in [("control", 0), ("gyro", 2), ("battery", 1), ("thrust", 3)]:
            self.failure(code, disable=[index])
        self.failure("braking", stop=4)
        self.failure("battery", auxiliary=8)
        self.failure("thrust", gravity=10)
        self.definition(
            "Cell_Battery_ResourceContainerInventoryDefinition",
            MaxDischargeRate=70,
            MaxCapacity=251,
        )
        self.failure("endurance")

    def test_side_plume_reaches_static_neighbour(self):
        self.flight()
        wall = Plan("Wall", catalog=self.catalog)
        wall.put("Brick", -3, 0, 0)
        result = assess([self.plan, wall], {}, **self.args)
        self.assertEqual(
            result["issues"][0],
            {
                "code": "exhaust",
                "index": 6,
                "blocker": {"root": "Wall", "index": 0, "kind": "Brick"},
            },
        )
        self.assertTrue(
            assess([self.plan, wall], {}, **{**self.args, "exhaust": 1})["ok"]
        )

    def test_trip_hits_obstacle_after_leaving_berth(self):
        self.drive()
        wall = Plan("Wall", catalog=self.catalog)
        wall.put("Brick", 1, 0, -80)
        report = assess([self.plan, wall], {}, **self.args)
        self.assertFalse(report["ok"])
        self.assertEqual(report["issues"][0]["code"], "sweep")
        self.assertEqual(report["issues"][0]["root"], "Wall")
        self.assertTrue(
            assess([self.plan, wall], {}, **{**self.args, "speed": 5})["ok"]
        )

    def test_traction_speed_spacing_and_mirror(self):
        self.drive()
        result = self.assess()
        self.assertTrue(result["ok"])
        self.assertEqual(result["drive"]["wheelbase_m"], 0.5)
        self.assertEqual(result["drive"]["ideal_stop_m"], 10)
        self.assertEqual(result["straight_trip"]["seconds"], 8)
        self.failure("wheel_pair", disable=[3])
        self.failure("speed_limit", speed=16)
        self.failure("tyre_spacing", radius=0.3)
        self.failure("braking", friction=0.1)
        self.failure("braking", mass=1000)
        self.definition(
            "Tyre_WheelPropulsionControllerDefinition",
            Guid="unknown",
            PropulsionSpeedLimit=15,
        )
        with self.assertRaisesRegex(ValueError, "controller"):
            self.assess()

    def test_invalid_scenarios_and_mismatched_sdk(self):
        self.flight()
        for changes in (
            {"mass": 0},
            {"stop": float("inf")},
            {"speed": True},
            {"disable": [-1]},
            {"disable": [1, 1]},
            {"exhaust": None},
            {"radius": 1},
            {"root": "X"},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.assess(**changes)
        self.definition("Jet_Server", Guid="other")
        with self.assertRaisesRegex(ValueError, "mismatch"):
            self.assess()
