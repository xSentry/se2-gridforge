"""Fictional generators, fuels and mounts. No installed game or SDK required."""

import unittest
from types import SimpleNamespace

from gridforge.operations import Reserves, armament


def budget(*devices, stock=None, charge=0, hydrogen=0, load=0):
    return Reserves(
        [(i, None, row) for i, row in enumerate(devices)],
        stock or {},
        charge,
        hydrogen,
        0,
        load,
    )


class Operations(unittest.TestCase):
    def test_dark_calm_return_and_charge_limit(self):
        b = budget(
            {"solar": 10},
            {"wind": 5},
            {"capacity": 100, "supply": 10, "charge_limit": 2},
            load=5,
        )
        issues = []
        day, _ = b.phase(10, 0.5, 1, issues)
        self.assertEqual(day["stored_after"], 20)
        self.assertEqual(day["net_battery_draw"], -2)
        night, _ = b.phase(4, 0, 0, issues)
        self.assertEqual(night["stored_after"], 0)
        self.assertEqual(issues, [])
        b.phase(1, 0, 0, issues)
        self.assertEqual(issues, [{"code": "endurance", "shortfall": 5}])

    def test_distinct_reactor_fuels_and_finite_slots(self):
        a = {"fuel": "GradeA", "reactor": 5, "fuel_slots": 1, "energy_per_item": 50}
        b = dict(a, fuel="GradeB", reactor=10)
        unit = budget(a, b, stock={"GradeA": 99, "GradeB": 1}, load=10)
        issues = []
        power, _ = unit.phase(10, 0, 0, issues)
        self.assertEqual(power["reactor"], 10)
        self.assertEqual(power["remaining_fuel_energy"], {"GradeA": 0, "GradeB": 0})
        self.assertFalse(issues)
        unit.phase(1, 0, 0, issues)
        self.assertIn("battery", [x["code"] for x in issues])
        unit = budget(a, a, b, stock={"GradeA": 1}, load=8)
        power, _ = unit.phase(1, 0, 0, [])
        self.assertEqual(power["reactor"], 5)
        self.assertEqual(power["reserve"], -3)

    def test_generator_cannot_spend_ice_twice(self):
        unit = budget(
            {"supply": 10, "capacity": 100},
            {"tank": 40, "discharge": 5},
            {"gas_per_ice": 2, "gas_output": 3},
            {"gas_rate": 7},
            stock={"OreIce": 6},
            hydrogen=0.5,
        )
        issues = []
        _, gas = unit.phase(4, 0, 0, issues)
        self.assertEqual((gas["ice_left"], gas["stored_after"]), (0, 4))
        self.assertFalse(issues)
        _, gas = unit.phase(1, 0, 0, issues)
        self.assertEqual(gas["generated"], 0)
        self.assertEqual(
            [x["code"] for x in issues], ["hydrogen_rate", "hydrogen_endurance"]
        )

    def test_rotated_fixed_mount_and_turret_sectors(self):
        fixed = SimpleNamespace(
            lower=(1, 0, 0), size=(3, 1, 1), forward="Right", up="Up"
        )
        turret = SimpleNamespace(
            lower=(1, 2, 0), size=(1, 1, 1), forward="Forward", up="Down"
        )
        wall = SimpleNamespace(lower=(6, 0, 0), size=(1, 3, 1))
        ship = SimpleNamespace(name="Ship", parts=[fixed, turret])
        berth = SimpleNamespace(name="Berth", parts=[wall])
        gun = {"ammo": "Shell", "ammo_slots": 2}
        guns = [
            (0, fixed, gun),
            (1, turret, dict(gun, range_m=20, min_elevation=0, max_elevation=90)),
        ]
        issues = []
        report = armament([ship], guns, {"Shell": 2}, ["Right", "Left"], 10, issues)
        self.assertFalse(issues)
        self.assertEqual(report["coverage"]["Right"], [0, 1])
        self.assertEqual(report["coverage"]["Left"], [1])
        self.assertEqual(report["coverage"]["Up"], [])
        report = armament([ship, berth], guns, {"Shell": 1}, ["Right"], 10, issues)
        self.assertEqual(
            report["weapons"][0]["blocked"]["Right"],
            {"root": "Berth", "index": 0, "distance_m": 0.5},
        )
        self.assertEqual(
            [x["code"] for x in issues], ["obstructed_weapon", "ammunition", "coverage"]
        )
        issues = []
        armament([ship], guns, {"Shell": 2}, ["Left"], 21, issues)
        self.assertEqual([x["code"] for x in issues], ["weapon_range", "coverage"])
