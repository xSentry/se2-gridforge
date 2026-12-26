"""Marmot fixture with synthetic rows and no SDK dependencies."""

import json
import runpy
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from gridforge import CUBE
from gridforge.engineering import analyze

EXAMPLE = Path(__file__).resolve().parents[1] / "examples/marmot.py"


class TenderStudy(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.catalog = self.base / "fixture.json"
        boxes = {
            CUBE: [2] * 3,
            "ArmorHalfLight50": [2, 2, 1],
            "ArmorSlopeLight50": [2] * 3,
            "ArmorHalfLongSlope50Light": [2, 1, 2],
            "DetailingSlope25": [1] * 3,
            "WheelCornerModule250": [2, 6, 4],
            "Battery150": [6, 4, 6],
            "Cockpit150": [6] * 3,
            "HydrogenTank500": [10, 20, 10],
            "Connector150": [6, 6, 4],
            "CargoContainer150": [6] * 3,
            "O2H2Generator150": [6, 6, 4],
            "ConveyorCurve200": [6, 8, 8],
            "ConveyorAdaptorStraight250": [6, 6, 10],
            "ConveyorAdaptorEnd150": [6, 6, 2],
            "ConveyorNodeJunction50": [2] * 3,
            "ConveyorShort150": [6, 6, 2],
            "ConveyorStraight250": [6, 6, 10],
            "Spotlight50": [2] * 3,
            "CornerLight50": [2, 1, 1],
            "ConveyorStraight50": [2] * 3,
            "TrussBlock50": [2] * 3,
        }
        rows = {
            name: {
                "prefab": f"00000000-0000-0000-0000-{i:012}",
                "min": [1, 0, -1],
                "size": size,
                "faces": ["Up", "Down", "Forward", "Backward", "Right", "Left"],
            }
            for i, (name, size) in enumerate(boxes.items(), 1)
        }
        self.catalog.write_text(json.dumps(rows))
        self.example = runpy.run_path(str(EXAMPLE))

    def test_six_wheels_and_preserved_studies(self):
        folder = self.base / "out"
        board = self.example["studies"](folder, self.catalog)
        self.assertEqual(
            [row["name"] for row in board["rows"]],
            ["Pylon", "Perch", "Saddle", "Marmot"],
        )
        root = json.loads((folder / "Marmot.json").read_text())["roots"][0]
        self.assertTrue(root["dynamic"])
        wheels = [
            (b["x"], b["z"], b.get("pose", "N"))
            for b in root["blocks"]
            if b["kind"] == "WheelCornerModule250"
        ]
        self.assertEqual(
            wheels,
            [
                (5, 4, "S"),
                (-7, 4, "N"),
                (5, 20, "S"),
                (-7, 20, "N"),
                (5, 32, "S"),
                (-7, 32, "N"),
            ],
        )
        with self.assertRaises(FileExistsError):
            self.example["studies"](folder, self.catalog)

    def test_trunk_and_gas_branch(self):
        # Check the authored runs without relying on placement indices.
        # Only the SDK check can verify actual sockets and recipes.
        plan, _ = self.example["tender"](catalog=self.catalog)

        def part(x, y, z):
            return plan.parts[plan.cells[x, y, z]]

        self.assertEqual(
            [part(0, 3, z).kind for z in (2, 12, 20, 24, 26, 34, 41)],
            [
                "ConveyorCurve200",
                "ConveyorAdaptorStraight250",
                "CargoContainer150",
                "ConveyorShort150",
                "ConveyorShort150",
                "ConveyorStraight250",
                "Connector150",
            ],
        )
        self.assertEqual(part(0, 3, 41).forward, "Backward")
        self.assertEqual(part(0, 8, 2).kind, "Cockpit150")
        for y in (6, 8):
            self.assertEqual(part(0, y, 12).forward, "Up")
        self.assertEqual(
            [part(0, 10, z).kind for z in (10, 12, 14, 16, 18)],
            [
                "O2H2Generator150",
                "ConveyorNodeJunction50",
                "ConveyorStraight50",
                "ConveyorAdaptorEnd150",
                "HydrogenTank500",
            ],
        )

    def test_service_and_wheel_obstructions(self):
        for cell in ((0, 12, 39), (0, 3, 42), (7, 4, 11), (-9, 4, 11)):
            with self.subTest(cell=cell):
                plan, checks = self.example["tender"](catalog=self.catalog)
                self.assertTrue(analyze([plan], checks)["ok"])
                plan.put(CUBE, *cell)
                self.assertEqual(
                    analyze([plan], checks)["issues"][0]["code"], "clearance"
                )
