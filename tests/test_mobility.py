"""Exercise SDK-driven flight and driving with one-cell fictional machines."""

import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from gridforge import Plan
from gridforge.mobility import assess
from gridforge.project import document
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
        config = self.blocks.parent / "System/Configurations"
        config.mkdir(parents=True)
        self.definition(
            "../System/Configurations/ThrustClassesConfiguration",
            ThrustClasses=[
                {
                    "$Key": kind,
                    "$Value": {"MinThrustAirDensity": low, "MaxThrustAirDensity": high},
                }
                for kind, low, high in [
                    ("Ion", 0.75, 0.25),
                    ("Atmospheric", 0.25, 0.75),
                    ("Hydrogen", -1, 0),
                ]
            ],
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

    def test_density_transition_and_gravity(self):
        self.flight()
        phases = [
            {
                "seconds": 12,
                "density": 0.5,
                "end_density": 0,
                "gravity": 2,
                "rise_m": 30,
            },
            {
                "seconds": 12,
                "density": 0,
                "end_density": 0.5,
                "gravity": 2,
                "rise_m": -30,
            },
        ]
        result = self.assess(phases=phases, speed=5, margin=0.25)
        self.assertTrue(result["ok"], result["issues"])
        first, last = result["phases"]
        self.assertEqual(
            [s["density"] for s in first["flight"]["density_samples"]], [0, 0.25, 0.5]
        )
        self.assertEqual(first["flight"]["lift_ratio"], 2.5)
        self.assertEqual(last["power"]["stored_before"], 7000 - 12 * 63)
        self.failure("battery_reserve", phases=phases, speed=5, end_charge=0.8)
        self.failure("vertical_time", phases=[dict(phases[0], seconds=1)], speed=5)
        self.failure("lift_margin", phases=phases, speed=5, margin=2)
        self.failure("thrust", density=1)
        self.failure("endurance", phases=phases, speed=5, charge=0.2)
        with self.assertRaisesRegex(ValueError, "gravity and density"):
            self.assess(phases=[{"seconds": 10}])
        with self.assertRaisesRegex(ValueError, "end_density"):
            self.assess(phases=[phases[0], phases[0]])
        self.definition(
            "Jet_ThrusterDefinition",
            ThrustClass="Atmospheric",
            ThrustPower=100,
            ResourcesRequiredToThrust=10,
        )
        self.assertTrue(self.assess(density=1)["ok"])
        self.failure("thrust", density=0)
        self.definition(
            "Jet_ThrusterDefinition",
            ThrustClass="Hydrogen",
            ThrustPower=100,
            ResourcesRequiredToThrust=10,
        )
        report = self.assess(density=1)
        self.assertEqual(report["power"]["demand"], 3)
        self.assertEqual(report["hydrogen"]["demand"], 60)
        self.failure("hydrogen_storage")
        self.definition(
            "Jet_ThrusterDefinition",
            ThrustClass="Unknown",
            ThrustPower=100,
            ResourcesRequiredToThrust=10,
        )
        with self.assertRaisesRegex(ValueError, "Unsupported thrust"):
            self.assess()

    def test_declared_mission_is_enforced_by_cli(self):
        self.flight()
        path = self.base / "plan.json"
        out = self.base / "output"
        profile = {
            "root": "Test",
            "mode": "flight",
            "mass": 10,
            "speed": 5,
            "stop": 10,
            "exhaust": 2,
            "phases": [{"seconds": 10, "gravity": 0, "density": 0}],
        }

        def run(command, *options):
            return subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "gridforge",
                    "--catalog",
                    str(self.catalog),
                    command,
                    str(path),
                    "--sdk",
                    str(self.base),
                    *options,
                ],
                capture_output=True,
                timeout=3,
                check=False,
            )

        path.write_text(json.dumps(document("Ship", [self.plan])))
        self.assertEqual(
            json.loads(run("validate").stdout)["unassessed_roots"], ["Test"]
        )
        missing = run("export", "--require-operations", "--output", str(out))
        self.assertEqual(json.loads(missing.stderr)["error"]["code"], "unassessed")
        self.assertFalse(out.exists())
        self.assertNotEqual(run("operate").returncode, 0)
        scenario = self.base / "profile.json"
        scenario.write_text(json.dumps(profile))
        self.assertEqual(
            json.loads(run("operate", "--profile", str(scenario)).stdout)[
                "unassessed_roots"
            ],
            [],
        )
        profile["phases"].append(
            {"name": "Return", "seconds": 105, "gravity": 0, "density": 0}
        )
        path.write_text(
            json.dumps(document("Ship", [self.plan], {"operations": [profile]}))
        )
        for command, options in (
            ("operate", []),
            ("validate", []),
            ("export", ["--output", str(out)]),
        ):
            result = run(command, *options)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"endurance", result.stderr)
            self.assertIn(b"Return", result.stderr)
        self.assertFalse(out.exists())

    def test_inherited_weapon_and_inventory(self):
        templates = self.blocks.parent / "Templates"
        templates.mkdir()
        (self.blocks.parent / "Items").mkdir()
        self.definition(
            "../Items/Cartridge", Guid="item", MassPerUnit=2, DisplayName="Cartridge"
        )
        self.definition(
            "../Templates/Weapon",
            Guid="base",
            RoundsPerMinute=90,
            AmmoTypes=[{"Value": "other"}],
        )
        self.definition(
            "Pilot_ProjectileWeaponDefinition",
            AmmoTypes={"Changed": [{"Index": 0, "Kind": "Update", "Value": "item"}]},
        )
        partial = (
            self.base
            / "GameData/Vanilla/Assets/Blocks/Pilot_ProjectileWeaponDefinition.partialdef"
        )
        partial.write_text(json.dumps({"$Value": {"BaseDefinition": "base"}}))
        self.definition(
            "Pilot_InventoryDefinition", WhitelistedItems=["item"], MaxMass=6
        )
        self.flight()
        self.failure("ammunition")
        result = self.assess(stock={"Cartridge": 4}, ammo_per_mount=4)
        self.assertEqual(result["armament"]["minimum_stock"], {"Cartridge": 4})
        self.assertEqual(result["armament"]["weapons"][0]["reload_from_cargo"], 1)
        self.assertEqual(result["equipment"][0]["rpm"], 90)
        self.definition(
            "Pilot_InventoryDefinition", WhitelistedItems=["other"], MaxMass=6
        )
        with self.assertRaisesRegex(ValueError, "rejected"):
            self.assess(stock={"Cartridge": 1})

    def test_mission_input_errors(self):
        self.flight()
        for change in (
            {"phases": []},
            {"phases": [{"seconds": 10, "wind": 0.5}]},
            {"phases": [{"seconds": 10, "unknown": 1}]},
            {"charge": 2},
            {"stock": {"item": True}},
            {"ammo_per_mount": 0},
            {"sectors": ["Right", "Right"]},
            {"density": float("nan")},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.assess(**change)
        self.failure("unrecognised_stock", stock={"Fake": 1})
